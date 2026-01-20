from django import forms
from django.core.exceptions import ValidationError
from .models import Drawing, Rating



class DrawingForm(forms.ModelForm):
    class Meta:
        model = Drawing
        fields = ['title', 'image','description']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Drawing Title'}),
            'description': forms.Textarea(attrs={'placeholder': 'Drawing History/Description'})
        }


class RatingForm(forms.ModelForm):
    score = forms.IntegerField(
        # label='შეაფასეთ ჩანახატი (1-5)', 
        widget=forms.RadioSelect(choices=[(i, str(i)) for i in range(1, 6)])
    )

    class Meta:
        model = Rating
        fields = ['score']

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        self.drawing = kwargs.pop('drawing', None)
        super().__init__(*args, **kwargs)

    # def clean(self):
    #     cleaned_data = super().clean()
    #     if self.user and self.drawing:
    #         exists = Rating.objects.filter(user=self.user, drawing=self.drawing).exists()
    #         if exists and not self.instance.pk:
    #             raise ValidationError("თქვენ უკვე შეაფასეთ ეს ჩანახატი.")
    #     return cleaned_data


class DrawingFilterForm(forms.Form):
    author_username = forms.CharField(
        required=False,
        label='Enter User',
        widget=forms.TextInput(attrs={'placeholder': 'find a user', 'class': 'form-control'})
    )