import json
from django.urls import reverse
from rest_framework.test import APIRequestFactory, APITestCase
from .model_factories import *
from .serializers import *
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.renderers import JSONRenderer
from django.db.models import Count

class SpeciesDetailViewTests(APITestCase):
    
    def setUp(self):
        """Sets up required objects/ data for models for testing"""
        self.geography = GeographyFactory.create(country_name="Kenya")
        self.habitat = HabitatFactory.create(habitat_type="forest")
        self.teeth = TeethFactory.create(teeth_size="large")
        self.diet = DietFactory.create(diet_type="herbivore")
        self.skeleton = SkeletonFactory.create(skeleton_type="robust")
        self.time_period = TimePeriodFactory.create(epoch="Pliocene",
                                                    epoch_subdivision="Zanclean",
                                                    start_year_mya=5.3,
                                                    end_year_mya=3.6,
                                                    estimated_oi_average=3)

        self.species = SpeciesFactory.create(
            genus_and_specie="Homo Erectus",
            arrival_time_period=1.8,
            cranial_capacity=950.0,
            height=165.0,
            current_country=self.geography,
            habitat=self.habitat,
            incisor_size=self.teeth,
            canine_size=self.teeth,
            diet=self.diet,
            skeleton=self.skeleton,
            time_period=self.time_period
        )

    def test_species_detail_view(self):
        """Test Species detail view returns correct data."""
        url = reverse('species-detail', kwargs={'genus_and_specie': self.species.genus_and_specie})
        response = self.client.get(url)

        # Check that the response is OK (status 200)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check that the genus_and_specie is returned in the response
        self.assertEqual(response.data['genus_and_specie'], self.species.genus_and_specie)
        self.assertEqual(response.data['heights'][0], self.species.height)
        self.assertEqual(response.data['diets'][0], self.species.diet.diet_type)
        self.assertEqual(response.data['habitats'][0], self.species.habitat.habitat_type)
        self.assertEqual(response.data['incisors_sizes'][0], self.species.incisor_size.teeth_size)
        self.assertEqual(response.data['canine_sizes'][0], self.species.canine_size.teeth_size)
    
    def test_species_detail_view_invalid_genus_and_specie(self):
        """Test that the API handles invalid genus_and_specie input"""
        url = reverse('species-detail', kwargs={'genus_and_specie': 'Invalid Genus & Specie!!'})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_species_detail_view_data_types(self):
        """Test that the correct data types are returned."""
        url = reverse('species-detail', kwargs={'genus_and_specie': self.species.genus_and_specie})
        response = self.client.get(url)
        self.assertIsInstance(response.data['genus_and_specie'], str)
        self.assertIsInstance(response.data['heights'], list)
        self.assertIsInstance(response.data['diets'], list)
        self.assertIsInstance(response.data['habitats'], list)
        self.assertIsInstance(response.data['incisors_sizes'], list)
        self.assertIsInstance(response.data['canine_sizes'], list)


class TechnologySerializerTests(APITestCase):
    def setUp(self):
        """Sets up required objects/ data for models for testing"""
        self.time_period = TimePeriodFactory.create(
            epoch="Pliocene", epoch_subdivision="Zanclean", start_year_mya=4.0, end_year_mya=3.7, estimated_oi_average=3
        )

    def test_create_technology_valid(self):
        """Test that Technology is created with a valid discovery_period."""
        valid_data = {
            'discovery_period': 3.9,
            'tools': 'Stone Tools',
        }

        serializer = TechnologySerializer(data=valid_data)
        self.assertTrue(serializer.is_valid())
        technology = serializer.save()

        # Check if the correct TimePeriod is assigned to the Technology instance
        self.assertEqual(technology.time_period, self.time_period)
        self.assertEqual(technology.discovery_period, valid_data['discovery_period'])

    def test_create_technology_invalid_discovery_period(self):
        """Test that a ValidationError is raised for an invalid discovery_period."""
        invalid_data = {
            'discovery_period': 1000,
            'tools': 'Stone tools'
        }

        serializer = TechnologySerializer(data=invalid_data)

        # Check that validation fails for invalid discovery_period
        with self.assertRaises(serializers.ValidationError):
            serializer.is_valid(raise_exception=True)

    def test_create_duplicate_technology(self):
        """Test that duplicate Technology entries are handled appropriately."""
        data = {
            'discovery_period': 3.9,
            'tools': 'Stone Tools',
        }

        serializer = TechnologySerializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        # Attempt to create the same entry again
        duplicate_serializer = TechnologySerializer(data=data)
        duplicate_serializer.is_valid(raise_exception=True)
        technology = duplicate_serializer.save()

        self.assertEqual(technology.tools, data['tools'])
        self.assertEqual(technology.discovery_period, data['discovery_period'])

    def test_create_technology_discovery_period_null(self):
        """Test that a ValidationError is raised when discovery_period is null."""
        data = {
            'discovery_period': None,
            'tools': 'Stone Tools',
        }

        serializer = TechnologySerializer(data=data)

        with self.assertRaises(serializers.ValidationError) as context:
            serializer.is_valid(raise_exception=True)

        self.assertIn('discovery_period', context.exception.detail)
        self.assertEqual(context.exception.detail['discovery_period'][0], 'This field may not be null.')

    def test_create_technology_edge_case_discovery_period(self):
        """Test that a Technology is created for boundary discovery_period values."""
        #boundary value
        edge_case_data = {
            'discovery_period': self.time_period.start_year_mya, 
            'tools': 'Boundary Tools',
        }

        serializer = TechnologySerializer(data=edge_case_data)
        self.assertTrue(serializer.is_valid())

        technology = serializer.save()

        self.assertEqual(technology.discovery_period, edge_case_data['discovery_period'])
        self.assertEqual(technology.time_period, self.time_period)

class GeographyAPITests(APITestCase):

    def setUp(self):
        """Sets up required objects/ data for models for testing"""
        self.geography = GeographyFactory.create(
            country_name="Canada",
            location="Ottawa",
            continent="North America"
        )
        self.valid_data = {
            'country_name': 'Mexico',
            'location': 'North America',
            'continent': 'America',
        }
        self.invalid_data_missing_fields = {
            'country_name': 'Mexico',
        }

        self.url = '/api/species/Geography'

    def test_create_geography_success(self):
        """Test that a Geography entry is created successfully with valid data."""
        response = self.client.post(self.url, self.valid_data)
        self.assertEqual(response.status_code, 201)
        created_geography = Geography.objects.get(country_name=self.valid_data['country_name'])
        self.assertEqual(created_geography.location, self.valid_data['location'])
        self.assertEqual(created_geography.continent, self.valid_data['continent'])

    def test_create_geography_missing_fields(self):
        """Test that a Geography entry cannot be created when required fields are missing."""
        response = self.client.post(self.url, self.invalid_data_missing_fields)
        self.assertEqual(response.status_code, 400)
        self.assertIn('location', response.data)
        self.assertIn('continent', response.data)

    def test_create_geography_invalid_data_types(self):
        """Test that a ValidationError is raised for invalid data types."""
        invalid_data = {
            'country_name': 123,
            'location': ['ghfh', 'ghfh', 'fjhgf'],
            'continent': ""
        }
        #testing to make sure there is a bad result
        response = self.client.post(self.url, invalid_data)
        self.assertEqual(response.status_code, 400)

class ToolDetailsViewTests(APITestCase):
    """Sets up required objects/ data for models for testing"""
    def setUp(self):
        self.time_period = TimePeriodFactory.create(
            epoch="Pliocene",
            epoch_subdivision="Zanclean",
            start_year_mya=5.3,
            end_year_mya=1.6,
            estimated_oi_average=3
        )
        self.tool_name = "Stone Tools"
        self.discovery_period = 3.9
        self.technology = Technology.objects.create(
            tools=self.tool_name,
            discovery_period=self.discovery_period,
            time_period=self.time_period
        )
        self.geography = GeographyFactory.create(country_name="Kenya")
        self.habitat = HabitatFactory.create(habitat_type="forest")
        self.teeth = TeethFactory.create(teeth_size="large")
        self.diet = DietFactory.create(diet_type="herbivore")
        self.skeleton = SkeletonFactory.create(skeleton_type="robust")

        self.species = SpeciesFactory.create(
            genus_and_specie="Homo Erectus",
            arrival_time_period=1.8,
            cranial_capacity=950.0,
            height=165.0,
            current_country=self.geography,
            habitat=self.habitat,
            incisor_size=self.teeth,
            canine_size=self.teeth,
            diet=self.diet,
            skeleton=self.skeleton,
            time_period=self.time_period
        )

        self.url = f'/api/technology/{self.tool_name}/'

    def test_get_tool_details_valid_tool(self):
        """Test that a valid tool returns the correct data."""
        response = self.client.get(self.url)
        
        # Check that this status code is 200
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check that the response contains the tool and associated species data
        self.assertIn('tools', response.data)
        self.assertIn('species', response.data)
        
        # Verify that the species count matches the expected number
        self.assertEqual(len(response.data['species']), 1)
        self.assertEqual(response.data['tools']['tools'], self.tool_name)
        self.assertEqual(response.data['species'][0]['genus_and_specie'], "Homo Erectus")

    def test_get_tool_details_invalid_tool(self):
        """Test that an invalid tool returns a 404 Not Found error."""
        invalid_tool_name = "Nonexistent Tool"
        url = f'/api/technology/{invalid_tool_name}/'
        
        response = self.client.get(url)

        # Check that this status code is 404
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        
        # Check that the error message contains the correct message
        self.assertEqual(response.data['detail'], f"Tool '{invalid_tool_name}' not found.")

class EpochSubdivisionViewTests(APITestCase):
    """Sets up required objects/ data for models for testing"""
    def setUp(self):
        self.time_period = TimePeriodFactory.create(
            epoch="Pliocene",
            epoch_subdivision="Zanclean",
            start_year_mya=5.3,
            end_year_mya=1.6,
            estimated_oi_average=3
        )

        self.tool_name = "Stone Tools"
        self.discovery_period = 3.9
        self.technology = Technology.objects.create(
            tools=self.tool_name,
            discovery_period=self.discovery_period,
            time_period=self.time_period
        )

        self.geography = GeographyFactory.create(country_name="Kenya")
        self.habitat = HabitatFactory.create(habitat_type="forest")
        self.teeth = TeethFactory.create(teeth_size="large")
        self.diet = DietFactory.create(diet_type="herbivore")
        self.skeleton = SkeletonFactory.create(skeleton_type="robust")

        self.species = SpeciesFactory.create(
            genus_and_specie="Homo Erectus",
            arrival_time_period=1.8,
            cranial_capacity=950.0,
            height=165.0,
            current_country=self.geography,
            habitat=self.habitat,
            incisor_size=self.teeth,
            canine_size=self.teeth,
            diet=self.diet,
            skeleton=self.skeleton,
            time_period=self.time_period
        )
        
        self.url = f'api/species/epoch/{self.time_period.epoch_subdivision}/'

    def test_get_epoch_subdivision_valid(self):
        """Test that a valid epoch subdivision returns the correct data."""
        
        self.url = f'/api/species/epoch/{self.time_period.epoch_subdivision}/'
        
        response = self.client.get(self.url)

        # Check that this response status code is 200 (OK)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check if this response contains the correct data
        self.assertIn('time_period', response.data)
        self.assertIn('incisor_sizes', response.data)
        self.assertIn('canine_sizes', response.data)
        self.assertIn('skeleton', response.data)

    def test_response_structure(self):
        """Test that the response structure matches the expected format."""
        self.url = f'/api/species/epoch/{self.time_period.epoch_subdivision}/'
        response = self.client.get(self.url)

        self.assertIsInstance(response.data['time_period'], dict)
        self.assertIsInstance(response.data['incisor_sizes'], list)
        self.assertIsInstance(response.data['canine_sizes'], list)
        self.assertIsInstance(response.data['skeleton'], list)

    def test_count_data_accuracy(self):
        """Test that the counts for incisor_sizes, canine_sizes, and skeleton are accurate."""
        
        # Create additional test data
        self.url = f'/api/species/epoch/{self.time_period.epoch_subdivision}/'
        TeethFactory.create(teeth_size="Medium")
        SkeletonFactory.create(skeleton_type="Robust")
        
        response = self.client.get(self.url)
        
        # Check if the counts are greater than 0 for each type
        self.assertGreater(len(response.data['incisor_sizes']), 0)
        self.assertGreater(len(response.data['canine_sizes']), 0)
        self.assertGreater(len(response.data['skeleton']), 0)
    

class FilteredSpeciesListViewTests(APITestCase):
    def setUp(self):
        """Sets up required objects/ data for models for testing"""
        self.time_period = TimePeriod.objects.create(
            epoch="Pliocene",
            epoch_subdivision="Zanclean",
            start_year_mya=5.3,
            end_year_mya=1.6,
            estimated_oi_average=3
        )
        
        self.diet = Diet.objects.create(diet_type="herbivore")
        self.skeleton = Skeleton.objects.create(skeleton_type="robust")
        self.teeth = Teeth.objects.create(teeth_size="large")

        self.country1 = Geography.objects.create(country_name="Kenya", continent="Africa")
        self.country2 = Geography.objects.create(country_name="Tanzania", continent="Africa")
        self.country3 = Geography.objects.create(country_name="India", continent="Asia")

        self.habitat1 = Habitat.objects.create(habitat_type="forest")
        self.habitat2 = Habitat.objects.create(habitat_type="savanna")


        Species.objects.create(
            genus_and_specie="Homo Erectus",
            cranial_capacity=950.0,
            height=180,
            diet=self.diet,
            skeleton=self.skeleton,
            canine_size=self.teeth,
            incisor_size=self.teeth,
            time_period=self.time_period,
            arrival_time_period=1.8,
            current_country=self.country1,
            habitat=self.habitat1,
        )
        Species.objects.create(
            genus_and_specie="Homo Habilis",
            cranial_capacity=950.0,
            height=180,
            diet=self.diet,
            skeleton=self.skeleton,
            canine_size=self.teeth,
            incisor_size=self.teeth,
            time_period=self.time_period,
            arrival_time_period=2.1,
            current_country=self.country1,
            habitat=self.habitat2,
        )
        Species.objects.create(
            genus_and_specie="Homo Sapiens",
            cranial_capacity=950.0,
            height=180,
            diet=self.diet,
            skeleton=self.skeleton,
            canine_size=self.teeth,
            incisor_size=self.teeth,
            time_period=self.time_period,
            arrival_time_period=0.2,
            current_country=self.country2,
            habitat=self.habitat1,
        )
        Species.objects.create(
            genus_and_specie="Homo Neanderthalensis",
            cranial_capacity=950.0,
            height=180,
            diet=self.diet,
            skeleton=self.skeleton,
            canine_size=self.teeth,
            incisor_size=self.teeth,
            time_period=self.time_period,
            arrival_time_period=0.4,
            current_country=self.country3,
            habitat=self.habitat2,
        )
    
    def test_filter_by_time_period_and_continent(self):
        """Verify the response contains species from the correct continent and time period."""
        url = reverse('species-filter', kwargs={
            'arrival_time_period_min': 0.1,
            'arrival_time_period_max': 2.0,
            'continent': "Africa"
        })
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

        self.assertIn("Kenya", response.data)
        self.assertIn("Tanzania", response.data)
        self.assertNotIn("India", response.data)

    def test_group_by_country(self):
        """Check grouping for each country."""
        url = reverse('species-filter', kwargs={
            'arrival_time_period_min': 0.1,
            'arrival_time_period_max': 2.0,
            'continent': "Africa"
        })
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

        # Check grouping for Kenya
        kenya_species = response.data.get("Kenya", [])
        self.assertEqual(len(kenya_species), 1)  # One species in Kenya within range

        # Check grouping for Tanzania
        tanzania_species = response.data.get("Tanzania", [])
        self.assertEqual(len(tanzania_species), 1)  # One species in Tanzania

    def test_species_at_time_period_boundary(self):
        """Check species at the boundary"""
        url = reverse('species-filter', kwargs={
            'arrival_time_period_min': 1.8,
            'arrival_time_period_max': 2.1,
            'continent': "Africa"
        })
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)


        self.assertIn("Kenya", response.data)
        kenya_species = response.data.get("Kenya", [])
        self.assertEqual(len(kenya_species), 2)  # Two species match boundaries
    
class SpeciesPostSerializerTestCase(APITestCase):
    def setUp(self):
        """Sets up required objects/ data for models for testing"""
        self.time_period = TimePeriod.objects.create(
            epoch="Pliocene",
            epoch_subdivision="Zanclean",
            start_year_mya=5.3,
            end_year_mya=1.6,
            estimated_oi_average=3
        )
        
        self.diet = Diet.objects.create(diet_type="herbivore")
        self.skeleton = Skeleton.objects.create(skeleton_type="robust")
        self.teeth = Teeth.objects.create(teeth_size="large")

        self.country1 = Geography.objects.create(country_name="Kenya", location="East Africa", continent="Africa")
        self.habitat1 = Habitat.objects.create(habitat_type="forest")

    def test_species_post_serializer_creation(self):
        """Test serializer and assert the saved object."""
        data = {
            "genus_and_specie": "Homo Erectus",
            "arrival_time_period": 1.8,
            "cranial_capacity": 950.0,
            "height": 180,
            "current_country": self.country1.country_name,
            "habitat": self.habitat1.habitat_type,
            "incisor_size": self.teeth.teeth_size,
            "canine_size": self.teeth.teeth_size,
            "diet": self.diet.diet_type,
            "skeleton": self.skeleton.skeleton_type,
        }

        # Test the serializer
        serializer = SpeciesPostSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        species = serializer.save()

        # Assert the saved object
        self.assertEqual(species.genus_and_specie, data["genus_and_specie"])
        self.assertEqual(species.arrival_time_period, data["arrival_time_period"])
        self.assertEqual(species.current_country, self.country1)
        self.assertEqual(species.habitat, self.habitat1)
        self.assertEqual(species.diet, self.diet)

    def test_species_detail_serializer(self):
        """Focuses on testing the serialization of an existing Species object"""
        species = Species.objects.create(
            genus_and_specie="Homo Neanderthalensis",
            cranial_capacity=1400.0,
            height=165,
            diet=self.diet,
            skeleton=self.skeleton,
            canine_size=self.teeth,
            incisor_size=self.teeth,
            time_period=self.time_period,
            arrival_time_period=0.4,
            current_country=self.country1,
            habitat=self.habitat1,
        )

        # Serialize the species
        serializer = SpeciesPostSerializer(instance=species)
        data = serializer.data

        # Assert the serialized data
        self.assertEqual(data["genus_and_specie"], "Homo Neanderthalensis")
        self.assertEqual(data["arrival_time_period"], 0.4)
        self.assertEqual(data["current_country"], "Kenya")
        self.assertEqual(data["habitat"], "forest")
    def test_species_grouping_and_counting(self):
        """Verifies that the species data is grouped and counted correctly."""
        Species.objects.create(
            genus_and_specie="Homo Erectus",
            cranial_capacity=950.0,
            height=180,
            diet=self.diet,
            skeleton=self.skeleton,
            canine_size=self.teeth,
            incisor_size=self.teeth,
            time_period=self.time_period,
            arrival_time_period=1.8,
            current_country=self.country1,
            habitat=self.habitat1,
        )
        Species.objects.create(
            genus_and_specie="Homo Habilis",
            cranial_capacity=650.0,
            height=160,
            diet=self.diet,
            skeleton=self.skeleton,
            canine_size=self.teeth,
            incisor_size=self.teeth,
            time_period=self.time_period,
            arrival_time_period=2.1,
            current_country=self.country1,
            habitat=self.habitat1,
        )

        # Group and count
        grouped_data = Species.objects.values(
            "current_country__country_name", "habitat__habitat_type"
        ).annotate(count=Count("id"))

        # Assert grouping and counting
        self.assertEqual(len(grouped_data), 1)
        self.assertEqual(grouped_data[0]["current_country__country_name"], "Kenya")
        self.assertEqual(grouped_data[0]["habitat__habitat_type"], "forest")
        self.assertEqual(grouped_data[0]["count"], 2)
