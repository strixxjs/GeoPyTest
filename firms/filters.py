import django_filters
from .models import Firm

class FirmFilter(django_filters.FilterSet):
    state = django_filters.CharFilter(method='filter_state_multi')
    borough = django_filters.CharFilter(method='filter_borough_multi')
    state_ic = django_filters.CharFilter(field_name='state', lookup_expr='icontains')
    borough_ic = django_filters.CharFilter(field_name='borough', lookup_expr='icontains')

    def filter_state_multi(self, qs, name, value):
        values = self.request.GET.getlist(name)
        return qs.filter(state__in=values) if values else qs

    def filter_borough_multi(self, qs, name, value):
        values = self.request.GET.getlist(name)
        return qs.filter(borough__in=values) if values else qs

    class Meta:
        model = Firm
        fields = ['state', 'borough', 'business_name']
