from rest_framework import serializers
from .models import Firm

class FirmSerializer(serializers.ModelSerializer):
    class Meta:
        model = Firm
        fields = ('id', 'business_name', 'address', 'state', 'borough')
