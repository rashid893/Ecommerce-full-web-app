from django import forms


class ProductSearchForm(forms.Form):
    q = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Search products...'
    }))
    category = forms.CharField(required=False)
    brand = forms.CharField(required=False)
    min_price = forms.DecimalField(required=False, widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Min'}))
    max_price = forms.DecimalField(required=False, widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Max'}))
    sort = forms.ChoiceField(required=False, choices=[
        ('', 'Relevance'),
        ('newest', 'Newest'),
        ('price_asc', 'Price: Low to High'),
        ('price_desc', 'Price: High to Low'),
        ('best_selling', 'Best Selling'),
        ('top_rated', 'Top Rated'),
    ], widget=forms.Select(attrs={'class': 'form-select'}))
    in_stock = forms.BooleanField(required=False)
    on_sale = forms.BooleanField(required=False)
