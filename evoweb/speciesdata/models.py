from django.db import models

class Geography(models.Model):
    country_name = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    continent = models.CharField(max_length=100)

    def __str__(self):
        return self.country_name

class Habitat(models.Model):
    habitat_type = models.CharField(max_length=100)

    def __str__(self):
        return self.habitat_type

class Diet(models.Model):
    diet_type = models.CharField(max_length=100)

    def __str__(self):
        return self.diet_type

class Skeleton(models.Model):
    skeleton_type = models.CharField(max_length=100)

    def __str__(self):
        return self.skeleton_type

class Teeth(models.Model):
    teeth_size = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.teeth_size

class TimePeriod(models.Model):
    epoch = models.CharField(max_length=100)
    epoch_subdivision = models.CharField(max_length=100)
    start_year_mya = models.FloatField()
    end_year_mya = models.FloatField()
    estimated_oi_average = models.FloatField()
    def __str__(self):
        return self.epoch_subdivision

class Technology(models.Model):
    discovery_period = models.FloatField()
    tools = models.CharField(max_length=100)
    time_period = models.ForeignKey(TimePeriod, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.tools} (Discovered around {self.discovery_period} Mya)"

class Species(models.Model):
    genus_and_specie = models.CharField(max_length=100)
    arrival_time_period = models.FloatField()
    cranial_capacity = models.FloatField()
    height = models.FloatField()

    # Foreign keys linking to other models
    time_period = models.ForeignKey(TimePeriod, on_delete=models.CASCADE)
    current_country = models.ForeignKey(Geography, on_delete=models.CASCADE)
    habitat = models.ForeignKey(Habitat, on_delete=models.CASCADE)
    incisor_size = models.ForeignKey(Teeth, on_delete=models.CASCADE, related_name='incisor_species')
    canine_size = models.ForeignKey(Teeth, on_delete=models.CASCADE, related_name='canine_species')
    diet = models.ForeignKey(Diet, on_delete=models.CASCADE)
    skeleton = models.ForeignKey(Skeleton, on_delete=models.CASCADE)
    def __str__(self):
        return self.genus_and_specie