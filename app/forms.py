from django import forms
from .models import Record, Category


class RecordForm(forms.ModelForm):
    class Meta:
        model = Record
        fields = ['amount', 'category', 'type', 'date', 'note']
        labels = {
            'amount': '金额',
            'category': '分类',
            'type': '类型',
            'date': '日期',
            'note': '备注'
        }
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'})
        }


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        labels = {
            'name': '分类名称'
        }