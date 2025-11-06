import factory
from django.test import TestCase
from django.conf import settings
from django.core.files import File

from .models import *

class GeographyFactory(factory.django.DjangoModelFactory):
    country_name = factory.Faker('country')
    location = "East Africa"
    continent = "Africa"

    class Meta:
        model = Geography

class HabitatFactory(factory.django.DjangoModelFactory):
    habitat_type = "forest-gallery"

    class Meta:
        model = Habitat

class DietFactory(factory.django.DjangoModelFactory):
    diet_type = "dry fruits"

    class Meta:
        model = Diet

class SkeletonFactory(factory.django.DjangoModelFactory):
    skeleton_type = "light"

    class Meta:
        model = Skeleton

class TeethFactory(factory.django.DjangoModelFactory):
    teeth_size = "big"

    class Meta:
        model = Teeth

class TimePeriodFactory(factory.django.DjangoModelFactory):
    epoch = "Pliocene"
    epoch_subdivision = "Zanclean"
    start_year_mya = 5.3  # Matches FloatField in your model
    end_year_mya = 3.6  # Matches FloatField in your model
    estimated_oi_average = 3.0  # Matches FloatField in your model
    
    class Meta:
        model = TimePeriod

class TechnologyFactory(factory.django.DjangoModelFactory):
    discovery_period = 4.0  # Matches FloatField in your model
    tools = "tool"
    time_period = factory.SubFactory(TimePeriodFactory)

    class Meta:
        model = Technology

class SpeciesFactory(factory.django.DjangoModelFactory):
    genus_and_specie = "Australopithecus Anamensis"
    arrival_time_period = 4.59560572  # Matches FloatField in your model
    cranial_capacity = 281.19  # Matches FloatField in your model
    height = 132.33  # Matches FloatField in your model

    # Foreign keys linking to other models
    time_period = factory.SubFactory(TimePeriodFactory)
    current_country = factory.SubFactory(GeographyFactory)
    habitat = factory.SubFactory(HabitatFactory)
    incisor_size = factory.SubFactory(TeethFactory)
    canine_size = factory.SubFactory(TeethFactory)
    diet = factory.SubFactory(DietFactory)
    skeleton = factory.SubFactory(SkeletonFactory)

    class Meta:
        model = Species