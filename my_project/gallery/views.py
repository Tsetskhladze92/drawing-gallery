from django.shortcuts import render, redirect
from django.views.generic import CreateView, DetailView, ListView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from .models import Drawing, DrawingImage, Rating
from .forms import DrawingFilterForm, DrawingForm, RatingForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Avg
from django.conf import settings
from .mixins import QueryParamsMix
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.urls import reverse
from django.db.models import Q



class DrawingCreateView(LoginRequiredMixin, QueryParamsMix, CreateView):
    model = Drawing
    form_class = DrawingForm
    template_name = 'gallery/drawing_add.html'
    success_url = reverse_lazy('drawing_list')

    def form_valid(self, form):
        form.instance.author = self.request.user
        self.object = form.save()

        files = self.request.FILES.getlist('extra_images')
        for index, uploaded_file in enumerate(files):
            new_name = f'drawing_{self.object.pk}_extra_{index}_{uploaded_file.name}'
           
            file_content = ContentFile(uploaded_file.read())
            path = default_storage.save(f'drawings/extra/{new_name}', file_content)

            DrawingImage.objects.create(drawing=self.object, image = path)
        
        messages.success(self.request, 'Drawing added successfully!')
        return redirect(self.get_success_url())
       
    
class DrawingListView(ListView):
    model = Drawing
    template_name = 'gallery/drawing_list.html'
    context_object_name = 'drawings'
    ordering = ['-created_at']
    paginate_by = settings.PAGINATE_BY
  
    def get_queryset(self):
        queryset = super().get_queryset().select_related('author')
        queryset = queryset.annotate(avg_rating=Avg('ratings__score'))

        self.author_username = self.request.GET.get('author_username', '').strip()
        if self.author_username:
           queryset = queryset.filter(author__username__icontains=self.author_username)

        return queryset.distinct()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = DrawingFilterForm(self.request.GET)
        context['author_username'] = self.author_username
        
    
        if self.author_username and not context['drawings']:
            context['no_results'] = True
        else:
            context['no_results'] = False
        
        return context


class DrawingDetailView(DetailView):
    model = Drawing
    template_name = 'gallery/drawing_detail.html'
    context_object_name = 'drawing'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        drawing = self.object
        context['extra_images'] = drawing.extra_images.all()

        context['average_rating'] = drawing.get_average_rating()
        
        user_rating = None
        if self.request.user.is_authenticated:
            user_rating = Rating.objects.filter(drawing=drawing, user=self.request.user).first()

            context['rating_form'] = RatingForm(instance=user_rating)
            context['user_rated'] = user_rating is not None

        else:
            context['rating_form'] = RatingForm()
            context['user_rated'] = False

        return context

class DrawingUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Drawing
    form_class = DrawingForm
    template_name = 'gallery/drawing_edit.html'

    def test_func(self):
        return self.get_object().author == self.request.user

    def handle_no_permission(self):
        messages.error(self.request, "You do not have permission to edit this drawing.")
        return redirect('drawing_list')
    
    def get_context_data(self, **kwargs):
        context =  super().get_context_data(**kwargs)

        drawing = self.get_object()

        context['extra_images'] = drawing.extra_images.all()

        return context

    def form_valid(self, form):

        self.object = form.save()

        files = self.request.FILES.getlist('extra_images')

        for uploaded_file in files:
            if uploaded_file:
                DrawingImage.objects.create(drawing= self.object, image = uploaded_file)

        messages.success(self.request, 'Drawing updated successfully!')
        return redirect(reverse('drawing_detail', kwargs={'pk': self.object.pk}))
    
    
@login_required
@require_POST
def rating_add(request, pk):
    try:
        drawing = Drawing.objects.get(pk=pk)
    except Drawing.DoesNotExist:
        messages.error(request, 'Drawing not found.')
        return redirect('drawing_list')
    
    existing_rating = Rating.objects.filter(drawing=drawing, user=request.user).first()
    rating_form = RatingForm(request.POST, instance=existing_rating, user=request.user, drawing=drawing)

    if rating_form.is_valid():
        rating = rating_form.save(commit=False)
        rating.drawing = drawing
        rating.user = request.user
        rating.save()
        messages.success(request, 'Your rating has been updated!')
    else:
        pass
    return redirect('drawing_detail', pk=pk)

   

class DrawingImageDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = DrawingImage

    def get_success_url(self):
        drawing_pk = self.object.drawing.pk
        messages.success(self.request, 'Additional photo deleted successfully!.')
        return reverse_lazy('drawing_edit', kwargs={'pk': drawing_pk})
    
    def test_func(self):
        return self.get_object().drawing.author == self.request.user
    
    def post(self, request, *args, **kwargs):

        self.object = self.get_object()
        self.object.image.delete(save=False)
        return super().post(request, *args, **kwargs)
    

class DrawingDeleteView(LoginRequiredMixin,UserPassesTestMixin, DeleteView):
    model = Drawing
    template_name = 'gallery/drawing_confirm_delete.html'
    success_url = reverse_lazy('drawing_list')


    def test_func(self):
        drawing = self.get_object()
        return self.request.user == drawing.author
    
    def handle_no_permission(self):
        messages.error(self.request, 'You do not have permission to delete this drawing.')
        return super().handle_no_permission()