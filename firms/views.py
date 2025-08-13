from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from .models import Firm
from .serializers import FirmSerializer
from .filters import FirmFilter

class FirmViewSet(viewsets.ModelViewSet):
    queryset = Firm.objects.all()
    serializer_class = FirmSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = FirmFilter

@api_view(['GET'])
def list_states(request):
    states = (Firm.objects.exclude(state__isnull=True)
                         .exclude(state__exact="")
                         .values_list('state', flat=True)
                         .distinct().order_by('state'))
    return Response(list(states))

@api_view(['GET'])
def list_boroughs(request):
    boroughs = (Firm.objects.exclude(borough__isnull=True)
                           .exclude(borough__exact="")
                           .values_list('borough', flat=True)
                           .distinct().order_by('borough'))
    return Response(list(boroughs))