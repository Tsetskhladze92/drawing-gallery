from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Avg


class Drawing(models.Model):
    title = models.CharField(max_length=100)
    image = models.ImageField(upload_to='drawings/', max_length=255)
    description = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
    def get_average_rating(self):
        average = self.ratings.aggregate(Avg('score'))['score__avg']
        if average:
            return round(average, 2)
        return 0
    

class Rating(models.Model):
    drawing = models.ForeignKey(Drawing, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    score = models.IntegerField(default=0, validators=[MinValueValidator(1), MaxValueValidator(5)])
    
    class Meta:
        unique_together = ('drawing', 'user')

    def __str__(self):
        return f'{self.user.username} rated "{self.drawing.title}" with {self.score}'


class DrawingImage(models.Model):
    drawing = models.ForeignKey(Drawing, on_delete=models.CASCADE, related_name='extra_images')
    image = models.ImageField(upload_to='drawings/extra/', max_length=255)

    def __str__(self):
        return f'Image for {self.drawing.title}'