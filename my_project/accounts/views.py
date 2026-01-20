from django.urls import reverse_lazy
from django.views import View
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import TemplateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Profile
from .forms import UserUpdateForm, ProfileUpdateForm

class RegisterView(View):
    template_name = 'accounts/register.html'

    def get(self, request):
        form = UserCreationForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registration completed successfully!')
            return redirect('login')
        return render(request, self.template_name, {'form': form})

class UserLoginView(LoginView):
    template_name = 'accounts/login.html'

class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/profile.html'


class UserLogoutView(LogoutView):
    next_page = reverse_lazy('login')


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = Profile
    form_class = ProfileUpdateForm
    template_name = 'accounts/profile_edit.html'
    success_url = reverse_lazy('profile')

    def get_object(self, queryset=None):
        profile, created = Profile.objects.get_or_create(user=self.request.user)
        return profile
    
    def get_context_data(self, **kwargs):
        context =  super().get_context_data(**kwargs)

        if self.request.method == 'POST':
            context['u_form'] = kwargs.get('u_form', UserUpdateForm(self.request.POST, instance=self.request.user))
            context['p_form'] = kwargs.get('p_form', self.get_form())
        else:
            context['u_form'] = UserUpdateForm(instance=self.request.user)
            context['p_form'] = self.get_form()
        return context
    
        
    def form_valid(self, form):
        profile = form.instance
        request = self.request
        u_form = UserUpdateForm(request.POST, instance=request.user)
        image_cleared = 'image-clear' in request.POST
        old_image = profile.image

        if u_form.is_valid():
            u_form.save()
            response = super().form_valid(form)
        else:
            return self.form_invalid(form)

        if image_cleared and profile.image and old_image.name != 'profile_pics/default.jpg':
            old_image.delete(save=False)
            profile.image = 'profile_pics/default.jpg'
            profile.save()
    
        messages.success(request, 'Profile updated successfully!')
        return response



