from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView
from django.urls import reverse_lazy

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(next_page=reverse_lazy('home')), name='logout'),
    path('upload/', views.UploadDocumentView.as_view(), name='upload'),
    path('my-uploads/', views.MyUploadsView.as_view(), name='my_uploads'),
    path('document/<int:pk>/', views.DocumentDetailView.as_view(), name='document_detail'),
    path('document/<int:pk>/edit/', views.EditDocumentView.as_view(), name='edit_document'),
    path('document/<int:pk>/delete/', views.DeleteDocumentView.as_view(), name='delete_document'),
    path('document/<int:pk>/download/', views.download_document, name='download_document'),
    path('document/<int:pk>/rate/', views.rate_document, name='rate_document'),
    path('search/', views.search_documents, name='search_documents'),
]
