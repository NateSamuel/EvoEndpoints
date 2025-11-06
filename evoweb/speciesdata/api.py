from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Count
from django_filters.rest_framework import DjangoFilterBackend

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import JSONParser
from rest_framework.decorators import api_view
from rest_framework.exceptions import NotFound
from rest_framework import status
from rest_framework import generics
from rest_framework import mixins

from .models import Species, Geography, Technology, TimePeriod
from .serializers import SpeciesPostSerializer, SpeciesDetailSerializer, GeographySerializer, TechnologySerializer, ToolDetailsSerializer, TimePeriodSerializer

"""These relate to the three POST endpoints created"""
class CreateSpeciesEntry(mixins.CreateModelMixin, generics.GenericAPIView):
    queryset = Species.objects.all()
    serializer_class = SpeciesPostSerializer

    def post(self, request, *args, **kwargs):
        # Handle the form submission and create the object
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
class CreateGeographyEntry(mixins.CreateModelMixin,
                         generics.GenericAPIView):
    queryset = Geography.objects.all()
    serializer_class = GeographySerializer

    def post(self, request, *args, **kwargs):
        return self.create(request, *args, **kwargs)

class CreateTechnologyEntry(mixins.CreateModelMixin,
                         generics.GenericAPIView):
    queryset = Technology.objects.all()
    serializer_class = TechnologySerializer

    def post(self, request, *args, **kwargs):
        return self.create(request, *args, **kwargs)

"""These relate to the four GET endpoints created"""
class FilteredSpeciesListView(APIView):
    """This filters species by arrival time period range and continent and groups the data per country"""
    def get(self, request, arrival_time_period_min, arrival_time_period_max, continent):
        species_queryset = Species.objects.filter(
            arrival_time_period__gte=arrival_time_period_min,
            arrival_time_period__lte=arrival_time_period_max,
            current_country__continent=continent
        ).select_related('habitat', 'current_country')

        # Group by country, species, and habitat and count the amounts
        grouped_data = (
            species_queryset.values(
                'current_country__country_name',
                'genus_and_specie',
                'habitat__habitat_type'
            )
            .annotate(count=Count('id'))
            .order_by('current_country__country_name')
        )

        # Create response data
        response_data = {}
        for item in grouped_data:
            country_name = item['current_country__country_name']
            species_name = item['genus_and_specie']
            habitat_type = item['habitat__habitat_type']
            count = item['count']

            species_data = {
                "genus_and_specie": species_name,
                "habitat": habitat_type,
                "count": count,
            }

            if country_name not in response_data:
                response_data[country_name] = []
            response_data[country_name].append(species_data)

        return Response(response_data)

class ToolDetailsView(APIView):
    """Creates a list of species that were located in the specific time period that the tool/technology was discovered"""
    def get(self, request, tool_name):
        # Get the tool from the Technology model
        try:
            tools = Technology.objects.get(tools=tool_name)
        except Technology.DoesNotExist:
            raise NotFound(f"Tool '{tool_name}' not found.")

        # Get the related time period
        time_period = tools.time_period

        # Get the species linked to this time period
        species = (
            Species.objects.filter(time_period=time_period)
            .values('genus_and_specie')
            .annotate(count=Count('genus_and_specie'))
        )

        # Prepare response data
        response_data = {
            "tools": tools,
            "species": species,
        }

        # Serialize the data
        serializer = ToolDetailsSerializer(response_data)
        return Response(serializer.data)

class EpochSubdivisionView(APIView):
    """This creates a list of physical species characteristics and time period details by submitting a specific Epoch sub-division (e.g., Piacenzian)."""
    def get(self, request, epoch_subdivision):
        # Fetch the TimePeriod entry based on the epoch_subdivision
        try:
            time_period = TimePeriod.objects.get(epoch_subdivision=epoch_subdivision)
        except TimePeriod.DoesNotExist:
            raise NotFound(f"No TimePeriod found for epoch_subdivision '{epoch_subdivision}'.")

        # Fetch all species linked to this time period
        species = Species.objects.filter(time_period=time_period)

        # Count occurrences of each teeth_size and skeleton type through the incisor_size, canine_size and skeleton foreign key
        incisor_size_counts = (
            species.values('incisor_size__teeth_size')
            .annotate(count=Count('incisor_size'))
            .order_by('-count')
        )
        canine_size_counts = (
            species.values('canine_size__teeth_size')
            .annotate(count=Count('canine_size'))
            .order_by('-count')
        )
        skeleton_type_counts = (
            species.values('skeleton__skeleton_type')
            .annotate(count=Count('skeleton'))
            .order_by('-count')
        )

        # Prepare the response
        response_data = {
            "time_period": TimePeriodSerializer(time_period).data,
            "incisor_sizes": list(incisor_size_counts),
            "canine_sizes": list(canine_size_counts),
            "skeleton": list(skeleton_type_counts),
        }

        return Response(response_data)

class SpeciesDetailView(APIView):
    """Creates a list of differing physical characteristics, diets, and habitats from a specific species"""
    def get(self, request, genus_and_specie):
        # Filter the Species entries matching the genus_and_specie
        species = Species.objects.filter(genus_and_specie=genus_and_specie)

        if not species.exists():
            raise NotFound(f"No species found with genus_and_specie '{genus_and_specie}'.")

        # Use the serializer to transform the data for the first result
        serializer = SpeciesDetailSerializer(species.first())

        # Return the serialized data
        return Response(serializer.data)