from django import forms


class CheckoutForm(forms.Form):
    # Billing
    billing_full_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    billing_email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))
    billing_phone = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    billing_address_line1 = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    billing_address_line2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    billing_city = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    billing_state = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    billing_postal_code = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    billing_country = forms.CharField(initial='US', widget=forms.TextInput(attrs={'class': 'form-control'}))

    same_as_billing = forms.BooleanField(required=False, initial=True,
                                          widget=forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'same_as_billing'}))

    # Shipping
    shipping_full_name = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    shipping_phone = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    shipping_address_line1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    shipping_address_line2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    shipping_city = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    shipping_state = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    shipping_postal_code = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    shipping_country = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))

    notes = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}))
    agree_terms = forms.BooleanField(widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get('same_as_billing'):
            for field in ['shipping_full_name', 'shipping_phone', 'shipping_address_line1',
                          'shipping_city', 'shipping_state', 'shipping_postal_code', 'shipping_country']:
                if not cleaned.get(field):
                    self.add_error(field, 'This field is required when shipping to a different address.')
        return cleaned
