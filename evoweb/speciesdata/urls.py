from django.urls import path, register_converter
from .views import index
from .api import CreateSpeciesEntry, CreateGeographyEntry, CreateTechnologyEntry, FilteredSpeciesListView, ToolDetailsView, EpochSubdivisionView, SpeciesDetailView

class FloatConverter:
    regex = r'\d+(\.\d+)?'

    def to_python(self, value):
        return float(value)

    def to_url(self, value):
        return str(value)
    
register_converter(FloatConverter, 'float')

urlpatterns = [
    path('', index, name='index'),
    path('api/species/create', CreateSpeciesEntry.as_view(), name='create-species'),
    path('api/species/Geography', CreateGeographyEntry.as_view(), name='create-geography'),
    path('api/species/Technology', CreateTechnologyEntry.as_view(), name='create-technology'),
    path('api/species/continent/<float:arrival_time_period_min>/<float:arrival_time_period_max>/<str:continent>/', 
        FilteredSpeciesListView.as_view(), 
        name='species-filter'),
    path('api/technology/<str:tool_name>/', ToolDetailsView.as_view(), name='tool-details'),
    path('api/species/epoch/<str:epoch_subdivision>/', EpochSubdivisionView.as_view(), name='epoch-subdivision'),
    path('api/species/<str:genus_and_specie>/', SpeciesDetailView.as_view(), name='species-detail'),
]