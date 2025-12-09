# backend/universities/urls.py
from django.urls import path
from .views import UniversityListByCountry, ProvinceList, UniversityByProvince,IngestUniversitiesAPIView


urlpatterns = [
    path("universities", UniversityListByCountry.as_view(), name="universities-by-country"),
    path("provinces", ProvinceList.as_view(), name="provinces"),
    path("universities/province", UniversityByProvince.as_view(), name="universities-by-province"),
    path("ingest", IngestUniversitiesAPIView.as_view(), name="ingest-universities"),

]
