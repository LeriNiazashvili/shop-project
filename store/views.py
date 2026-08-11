from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.db.models import Count
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from .models import Category, Product
from .forms import ProductForm


# ==============================
# საერთო ლოგიკა სამივე სიის view-სთვის
# (კატეგორიების annotate ყველგან ერთნაირად სჭირდება)
# ==============================
class StoreContextMixin:
    def get_categories(self):
        return Category.objects.annotate(
            product_count=Count('products')
        ).filter(product_count__gt=0)


# ==============================
# ყველა პროდუქტი (home)
# ==============================
class ProductListView(StoreContextMixin, ListView):
    model = Product
    template_name = 'store/home.html'
    context_object_name = 'products'

    def get_queryset(self):
        return Product.objects.all().order_by('price')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = self.get_categories()
        context['page_title'] = 'ყველა პროდუქტი'
        return context


# ==============================
# კატეგორიის მიხედვით გაფილტრული პროდუქტები
# ==============================
class CategoryProductListView(StoreContextMixin, ListView):
    model = Product
    template_name = 'store/home.html'
    context_object_name = 'products'

    def get_queryset(self):
        self.category = get_object_or_404(Category, id=self.kwargs['category_id'])
        return Product.objects.filter(category=self.category).order_by('price')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = self.get_categories()
        context['selected_category'] = self.category
        context['page_title'] = f'კატეგორია: {self.category.name}'
        return context


# ==============================
# ფასდაკლებული პროდუქტები
# ==============================
class DiscountedProductListView(StoreContextMixin, ListView):
    model = Product
    template_name = 'store/home.html'
    context_object_name = 'products'

    def get_queryset(self):
        return Product.objects.filter(is_discounted=True).order_by('price')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = self.get_categories()
        context['page_title'] = 'ფასდაკლებული პროდუქტები'
        return context


# ==============================
# პროდუქტის დამატება (Create)
# ==============================
class ProductCreateView(CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'store/product_form.html'
    success_url = reverse_lazy('home')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'ახალი პროდუქტის დამატება'
        return context


# ==============================
# პროდუქტის განახლება (Update)
# ==============================
class ProductUpdateView(UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'store/product_form.html'
    success_url = reverse_lazy('home')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = f'განახლება: {self.object.name}'
        return context


# ==============================
# პროდუქტის წაშლა (Delete)
# ==============================
class ProductDeleteView(DeleteView):
    model = Product
    template_name = 'store/product_confirm_delete.html'
    context_object_name = 'product'
    success_url = reverse_lazy('home')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'წაშლის დადასტურება'
        return context
