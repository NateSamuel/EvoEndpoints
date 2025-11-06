import csv
from django.core.management.base import BaseCommand
from speciesdata.models import Geography, Habitat, Diet, Skeleton, Teeth, TimePeriod, Technology, Species

class Command(BaseCommand):
    help = 'Import data from CSV files into the database'

    def handle(self, *args, **kwargs):
        # Import Geography
        with open('data/Geography.csv', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                Geography.objects.create(
                    country_name=row['country_name'],
                    location=row['location'],
                    continent=row['continent']
                )
        
        # Import Habitat
        with open('data/Habitat.csv', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                Habitat.objects.create(
                    habitat_type=row['habitat_type']
                )
        
        # Import Diet
        with open('data/Diet.csv', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                Diet.objects.create(
                    diet_type=row['diet_type']
                )
        
        # Import Skeleton
        with open('data/Skeleton.csv', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                Skeleton.objects.create(
                    skeleton_type=row['skeleton_type']
                )
        
        # Import Teeth
        with open('data/Teeth.csv', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                Teeth.objects.create(
                    teeth_size=row['teeth_size']
                )
        # Import TimePeriod
        with open('data/TimePeriod.csv', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                TimePeriod.objects.create(
                    epoch=row['epoch'],
                    epoch_subdivision=row['epoch_subdivision'],
                    start_year_mya=row['start_year_mya'],
                    end_year_mya=row['end_year_mya'],
                    estimated_oi_average=row['estimated_oi_average'],
                )
        
        # Import Technology
        with open('data/Technology.csv', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                # Fetch the corresponding TimePeriod instance
                time_period_instance = TimePeriod.objects.get(id=row['time_period'])
                
                # Create the Technology object with the TimePeriod instance
                Technology.objects.create(
                    discovery_period=row['discovery_period'],
                    tools=row['tools'],
                    time_period_id=time_period_instance.id,
                )
        
        # Import Species
        with open('data/Species.csv', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                # Fetch the related instances for foreign key fields
                time_period_instance = TimePeriod.objects.get(id=row['time_period'])
                current_country_instance = Geography.objects.get(id=row['current_country'])
                habitat_instance = Habitat.objects.get(id=row['habitat'])
                incisor_size_instance = Teeth.objects.get(id=row['incisor_size'])
                canine_size_instance = Teeth.objects.get(id=row['canine_size'])
                diet_instance = Diet.objects.get(id=row['diet'])
                skeleton_instance = Skeleton.objects.get(id=row['skeleton'])

                # Create the Species object with the related instances
                Species.objects.create(
                    genus_and_specie=row['genus_and_specie'],
                    arrival_time_period=row['arrival_time_period'],
                    cranial_capacity=row['cranial_capacity'],
                    height=row['height'],
                    time_period_id=time_period_instance.id,
                    current_country_id=current_country_instance.id,
                    habitat_id=habitat_instance.id,
                    incisor_size_id=incisor_size_instance.id,
                    canine_size_id=canine_size_instance.id,
                    diet_id=diet_instance.id,
                    skeleton_id=skeleton_instance.id,
                )

        self.stdout.write(self.style.SUCCESS('Data imported successfully!'))