from rest_framework import serializers
from .models import Geography, Habitat, Diet, Skeleton, Teeth, TimePeriod, Technology, Species

"""These are used by multiple endpoints"""
class HabitatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habitat
        fields = ['habitat_type']

class DietSerializer(serializers.ModelSerializer):
    class Meta:
        model = Diet
        fields = ['diet_type']

class SkeletonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skeleton
        fields = ['skeleton_type']

class TeethSerializer(serializers.ModelSerializer):
    class Meta:
        model = Teeth
        fields = ['teeth_size']

class TimePeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = TimePeriod
        fields = ['epoch',
                  'epoch_subdivision',
                  'start_year_mya',
                  'end_year_mya',
                  'estimated_oi_average']

"""This is primarily for the Geography POST Endpoint"""
class GeographySerializer(serializers.ModelSerializer):
    class Meta:
        model = Geography
        fields = ['country_name', 'location', 'continent']

    def validate_country_name(self, value):
        if not isinstance(value, str):
            raise serializers.ValidationError("Country name must be a string.")
        return value

    def validate_location(self, value):
        if not isinstance(value, str):
            raise serializers.ValidationError("Location must be a string.")
        return value

    def validate_continent(self, value):
        if not isinstance(value, str):
            raise serializers.ValidationError("Continent must be a string.")
        return value
    def create(self,validated_data):
        geography = Geography(**{**validated_data})
        geography.save()
        return geography

"""This is primarily for the Technoloy POST Endpoint"""
class TechnologySerializer(serializers.ModelSerializer):
    time_period = TimePeriodSerializer(read_only=True)

    class Meta:
        model = Technology
        fields = ['discovery_period', 'tools', 'time_period']

    def validate_discovery_period(self, value):
        # Check that discovery_period is a number within range
        if value > 23 or value < 0:
            raise serializers.ValidationError('Value must be between 0 and 20.')
        return value

    def create(self, validated_data):
        discovery_period = validated_data.get('discovery_period')

        # Try to find a matching TimePeriod based on discovery_period
        time_period_instance = TimePeriod.objects.filter(
            start_year_mya__gte=discovery_period,
            end_year_mya__lte=discovery_period
        ).first()

        # If no TimePeriod is found, raise a ValidationError
        if time_period_instance:
            validated_data['time_period'] = time_period_instance
        else:
            raise serializers.ValidationError({
                'discovery_period': 'No matching TimePeriod found for this value.'
            })

        # Create and return the Technology object
        technology = Technology.objects.create(**validated_data)
        return technology

"""These are for the Tool Details View GET Endpoint"""
class SpeciesOnlySerializer(serializers.ModelSerializer):
    class Meta:
        model = Species
        fields = ['genus_and_specie']

class ToolDetailsSerializer(serializers.Serializer):
    tools = TechnologySerializer()
    species = SpeciesOnlySerializer(many=True)

"""This is for the Species Details View GET Endpoint"""
class SpeciesDetailSerializer(serializers.ModelSerializer):
    # Including related fields
    heights = serializers.SerializerMethodField()
    diets = serializers.SerializerMethodField()
    habitats = serializers.SerializerMethodField()
    incisors_sizes = serializers.SerializerMethodField()
    canine_sizes = serializers.SerializerMethodField()

    class Meta:
        model = Species
        fields = [
            'genus_and_specie',
            'heights',
            'diets',
            'habitats',
            'incisors_sizes',
            'canine_sizes'
        ]
    # Get distinct heights, diets, habitats, incisor sizes, canine sizes for the specific species
    def get_heights(self, obj):
        return list(Species.objects.filter(genus_and_specie=obj.genus_and_specie).values_list('height', flat=True).distinct())
    def get_diets(self, obj):
        return list(Species.objects.filter(genus_and_specie=obj.genus_and_specie).values_list('diet__diet_type', flat=True).distinct())
    def get_habitats(self, obj):
        return list(Species.objects.filter(genus_and_specie=obj.genus_and_specie).values_list('habitat__habitat_type', flat=True).distinct())
    def get_incisors_sizes(self, obj):
        return list(Species.objects.filter(genus_and_specie=obj.genus_and_specie).values_list('incisor_size__teeth_size', flat=True).distinct())
    def get_canine_sizes(self, obj):
        return list(Species.objects.filter(genus_and_specie=obj.genus_and_specie).values_list('canine_size__teeth_size', flat=True).distinct())

"""This is for the Species POST Endpoint"""
class SpeciesPostSerializer(serializers.ModelSerializer): 

    time_period = TimePeriodSerializer(read_only=True)

    #Using slugfields so that users can select from a dropdown menu for these items.
    current_country = serializers.SlugRelatedField(
        queryset=Geography.objects.all(),
        slug_field='country_name'
    )
    habitat = serializers.SlugRelatedField(
        queryset=Habitat.objects.all(),
        slug_field='habitat_type'
    )
    incisor_size = serializers.SlugRelatedField(
        queryset=Teeth.objects.all(),
        slug_field='teeth_size'
    )
    canine_size = serializers.SlugRelatedField(
        queryset=Teeth.objects.all(),
        slug_field='teeth_size'
    )
    diet = serializers.SlugRelatedField(
        queryset=Diet.objects.all(),
        slug_field='diet_type'
    )
    skeleton = serializers.SlugRelatedField(
        queryset=Skeleton.objects.all(),
        slug_field='skeleton_type'
    )

    class Meta:
        model = Species
        fields = ['genus_and_specie',
                  'arrival_time_period',
                  'cranial_capacity',
                  'height',
                  'time_period',
                  'current_country',
                  'habitat',
                  'incisor_size',
                  'canine_size',
                  'diet',
                  'skeleton']
    
    def create(self,validated_data):

        # Work out the time_period based on arrival_time_period
        arrival_time_period = validated_data.get('arrival_time_period')
        if arrival_time_period:
            try:
                time_period_instance = TimePeriod.objects.filter(
                    start_year_mya__gte=arrival_time_period,
                    end_year_mya__lte=arrival_time_period
                ).first()
                if time_period_instance:
                    validated_data['time_period'] = time_period_instance
                else:
                    raise serializers.ValidationError({
                        'arrival_time_period': 'No matching TimePeriod found.'
                    })
            except TimePeriod.DoesNotExist:
                raise serializers.ValidationError({
                    'arrival_time_period': 'No matching TimePeriod found.'
                })


        species = Species(**{**validated_data})
        species.save()
        return species