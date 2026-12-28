import django_filters
from django import forms
from django.db.models import Case, F, IntegerField, Value, When

from .models import Category, Todo


class TrueFalseField(forms.NullBooleanField):
    """Accepts true or false, and rejects anything else instead of ignoring it."""

    widget = forms.TextInput

    def clean(self, value):
        if value in (None, ''):
            return None
        if value.lower() not in ('true', 'false'):
            raise forms.ValidationError('Must be true or false.')
        return value.lower() == 'true'


class TrueFalseFilter(django_filters.BooleanFilter):
    field_class = TrueFalseField


class TodoOrderingFilter(django_filters.OrderingFilter):
    # Priority is stored as text, so sorting it directly would be alphabetical
    PRIORITY_RANK = Case(
        When(priority=Todo.Priority.LOW, then=Value(1)),
        When(priority=Todo.Priority.MEDIUM, then=Value(2)),
        When(priority=Todo.Priority.HIGH, then=Value(3)),
        output_field=IntegerField(),
    )

    def filter(self, queryset, value):
        if not value:
            return queryset

        ordering = []
        for param in value:
            name = param.removeprefix('-')
            expression = self.PRIORITY_RANK if name == 'priority' else F(name)
            # Todos without a due date always go last
            if param.startswith('-'):
                ordering.append(expression.desc(nulls_last=True))
            else:
                ordering.append(expression.asc(nulls_last=True))
        # Newest first when values are equal, so pages stay consistent
        return queryset.order_by(*ordering, '-created_at', '-id')


def own_categories(request):
    if request is None or not request.user.is_authenticated:
        return Category.objects.none()
    return Category.objects.filter(user=request.user)


class TodoFilter(django_filters.FilterSet):
    completed = TrueFalseFilter(label='true or false')
    category = django_filters.ModelChoiceFilter(
        queryset=own_categories, label='ID of one of your categories')
    due_from = django_filters.DateFilter(
        field_name='due_date', lookup_expr='gte', label='Due on or after this date')
    due_to = django_filters.DateFilter(
        field_name='due_date', lookup_expr='lte', label='Due on or before this date')
    ordering = TodoOrderingFilter(
        fields=['due_date', 'priority', 'created_at', 'title'],
        label='Sort by one or more fields. Put - in front to reverse',
    )

    class Meta:
        model = Todo
        fields = ['completed', 'priority', 'category']
