from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, FormView
from .models import PDFDocument, Rating
from .forms import RegistrationForm, DocumentForm, RatingForm
from django.http import FileResponse, HttpResponseForbidden
from django.db import IntegrityError
from django.http import JsonResponse
from django.db.models import F
from django.db.models import Q, Avg
from django.http import JsonResponse

import time
class HomeView(ListView):
    model = PDFDocument
    template_name = 'home.html'
    context_object_name = 'documents'
    paginate_by = 9

    def get_queryset(self):
        qs = super().get_queryset()
        # sorting support via query params
        sort_by = self.request.GET.get('sort_by')
        order = self.request.GET.get('order', 'desc')

        # annotate average rating for sorting
        qs = qs.annotate(avg_rating=Avg('ratings__stars'))

        if sort_by == 'downloads':
            key = 'downloads_count'
        elif sort_by == 'rating':
            key = 'avg_rating'
        elif sort_by == 'title':
            key = 'title'
        else:
            # default sort by date
            key = 'created_at'

        if order == 'asc':
            qs = qs.order_by(key)
        else:
            qs = qs.order_by('-' + key)

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        # preserve current query params for pagination links
        params = self.request.GET.copy()
        if 'page' in params:
            params.pop('page')
        ctx['current_query'] = params.urlencode()
        ctx['current_sort_by'] = self.request.GET.get('sort_by', 'date')
        ctx['current_order'] = self.request.GET.get('order', 'desc')
        return ctx


class RegisterView(FormView):
    template_name = 'register.html'
    form_class = RegistrationForm
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        return super().form_valid(form)


class CustomLoginView(LoginView):
    template_name = 'login.html'


class DocumentDetailView(DetailView):
    model = PDFDocument
    template_name = 'document_detail.html'
    context_object_name = 'document'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        doc = self.get_object()
        ctx['avg_rating'] = doc.average_rating()
        ctx['rating_count'] = doc.rating_count()
        ctx['rating_form'] = RatingForm()
        if self.request.user.is_authenticated:
            try:
                ctx['user_rating'] = Rating.objects.get(user=self.request.user, document=doc)
            except Rating.DoesNotExist:
                ctx['user_rating'] = None
        return ctx


class UploadDocumentView(LoginRequiredMixin, CreateView):
    model = PDFDocument
    form_class = DocumentForm
    template_name = 'upload.html'
    success_url = reverse_lazy('my_uploads')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class MyUploadsView(LoginRequiredMixin, ListView):
    model = PDFDocument
    template_name = 'my_uploads.html'
    context_object_name = 'documents'

    def get_queryset(self):
        return PDFDocument.objects.filter(owner=self.request.user)


class OwnerRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        return obj.owner == self.request.user


class EditDocumentView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = PDFDocument
    form_class = DocumentForm
    template_name = 'edit_document.html'
    success_url = reverse_lazy('my_uploads')


class DeleteDocumentView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = PDFDocument
    template_name = 'delete_document.html'
    success_url = reverse_lazy('my_uploads')

    def delete(self, request, *args, **kwargs):
        obj = self.get_object()
        # delete files
        obj.cover_image.delete(save=False)
        obj.pdf_file.delete(save=False)
        return super().delete(request, *args, **kwargs)


@login_required
def download_document(request, pk):
    doc = get_object_or_404(PDFDocument, pk=pk)

    # ---------- 1) Ignore chunked/range requests ----------
    if request.headers.get("Range"):
        return FileResponse(
            doc.pdf_file.open('rb'),
            as_attachment=True,
            filename=f"{doc.title}.pdf"
        )

    # ---------- 2) Session de-duplication (prevents +2) ----------
    guard_key = f"download_guard_{pk}"
    now = int(time.time())
    last = request.session.get(guard_key)

    if not last or now - last > 10:   # 10 sec safety window
        PDFDocument.objects.filter(pk=pk).update(
            downloads_count=F('downloads_count') + 1
        )
        request.session[guard_key] = now
        request.session.modified = True

    # ---------- 3) Serve file ----------
    return FileResponse(
        doc.pdf_file.open('rb'),
        as_attachment=True,
        filename=f"{doc.title}.pdf"
    )

@login_required
def rate_document(request, pk):
    doc = get_object_or_404(PDFDocument, pk=pk)
    if doc.owner == request.user:
        # return JSON for AJAX, or 403 for normal
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'error': 'You cannot rate your own document.'}, status=403)
        return HttpResponseForbidden('You cannot rate your own document.')

    if request.method == 'POST':
        form = RatingForm(request.POST)
        if form.is_valid():
            stars = form.cleaned_data['stars']
            try:
                rating, created = Rating.objects.update_or_create(
                    user=request.user, document=doc, defaults={'stars': stars}
                )
            except IntegrityError:
                Rating.objects.filter(user=request.user, document=doc).delete()
                rating = Rating.objects.create(user=request.user, document=doc, stars=stars)

            # Return JSON if AJAX call
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                avg = doc.average_rating()
                count = doc.rating_count()
                return JsonResponse({'avg': avg, 'count': count, 'user_stars': rating.stars})

        # fallback redirect for non-AJAX
        return redirect('document_detail', pk=pk)
    return redirect('document_detail', pk=pk)


def search_documents(request):
    q = request.GET.get('q', '').strip()
    if not q:
        return JsonResponse({'results': []})
    # Prefer title matches first for better relevance and performance
    title_qs = PDFDocument.objects.filter(title__icontains=q).order_by('-created_at')[:7]
    if title_qs.exists():
        qs = title_qs
    else:
        qs = PDFDocument.objects.filter(description__icontains=q).order_by('-created_at')[:7]

    results = []
    for d in qs:
        results.append({
            'id': d.pk,
            'title': d.title,
            'cover': d.cover_image.url if d.cover_image else '',
            'avg': float(d.average_rating() or 0),
        })
    return JsonResponse({'results': results})
