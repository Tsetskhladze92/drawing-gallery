from django.urls import path
from .views import DrawingListView, DrawingDetailView, DrawingCreateView, DrawingUpdateView, rating_add, DrawingImageDeleteView, DrawingDeleteView


urlpatterns = [
    path('', DrawingListView.as_view(), name='drawing_list'),
    path('drawings/new/', DrawingCreateView.as_view(), name='drawing_create'),
    path('drawings/<int:pk>/edit/', DrawingUpdateView.as_view(), name='drawing_edit'),
    path('<int:pk>/', DrawingDetailView.as_view(), name='drawing_detail'),
    path('<int:pk>/rate/', rating_add, name='rating_add'),
    path('image/<int:pk>/delete/', DrawingImageDeleteView.as_view(), name='drawing_image_delete'),
    path('<int:pk>/delete/', DrawingDeleteView.as_view(), name='drawing_delete'),
]