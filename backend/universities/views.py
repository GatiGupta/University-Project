# # # backend/universities/views.py
# # from rest_framework.generics import ListAPIView
# # from rest_framework.views import APIView
# # from rest_framework.response import Response
# # from .models import University
# # from .serializers import UniversitySerializer

# # class UniversityListByCountry(ListAPIView):
# #     serializer_class = UniversitySerializer

# #     def get_queryset(self):
# #         country = self.request.query_params.get("country", "")
# #         if not country:
# #             return University.objects.none()
# #         return University.objects.filter(country__icontains=country)

# # class ProvinceList(APIView):
# #     def get(self, request, *args, **kwargs):
# #         country = request.query_params.get("country", "")
# #         if not country:
# #             return Response([])
# #         provinces = University.objects.filter(country__icontains=country)\
# #                                       .values_list("state_province", flat=True)\
# #                                       .distinct()
# #         provinces = [p for p in provinces if p]
# #         return Response(provinces)

# # class UniversityByProvince(ListAPIView):
# #     serializer_class = UniversitySerializer

# #     def get_queryset(self):
# #         country = self.request.query_params.get("country", "")
# #         province = self.request.query_params.get("province", "")
# #         qs = University.objects.all()
# #         if country:
# #             qs = qs.filter(country__icontains=country)
# #         if province:
# #             qs = qs.filter(state_province__icontains=province)
# #         return qs

# # class IngestUniversities(APIView):
# #     def get(self, request):
# #         import requests

# #         url = "http://universities.hipolabs.com/search"
# #         response = requests.get(url)
# #         data = response.json()

# #         University.objects.all().delete()

# #         for uni in data:
# #             University.objects.create(
# #                 name=uni.get("name"),
# #                 country=uni.get("country"),
# #                 state_province=uni.get("state-province") or "",
# #                 website=(uni.get("web_pages") or [""])[0],
# #             )

# #         return Response({"message": "Data ingested", "total": len(data)})
# # backend/universities/views.py
# import requests
# from django.db import transaction
# from rest_framework import status
# from rest_framework.generics import ListAPIView
# from rest_framework.views import APIView
# from rest_framework.response import Response

# from .models import University
# from .serializers import UniversitySerializer

# # Source JSON (full dataset)
# HIPOLABS_RAW_JSON = "https://raw.githubusercontent.com/Hipo/university-domains-list/refs/heads/master/world_universities_and_domains.json"


# class UniversityListByCountry(ListAPIView):
#     """
#     GET /api/universities?country=India
#     Returns universities whose country contains the query (case-insensitive).
#     """
#     serializer_class = UniversitySerializer

#     def get_queryset(self):
#         country = self.request.query_params.get("country", "").strip()
#         if not country:
#             # Return empty set if country param missing to avoid accidental full DB dumps.
#             return University.objects.none()
#         return University.objects.filter(country__icontains=country)


# class ProvinceList(APIView):
#     """
#     GET /api/provinces?country=India
#     Returns a unique list of non-empty state_province values for the given country.
#     """
#     def get(self, request, *args, **kwargs):
#         country = request.query_params.get("country", "").strip()
#         if not country:
#             return Response([], status=status.HTTP_200_OK)

#         provinces_qs = (
#             University.objects
#             .filter(country__icontains=country)
#             .values_list("state_province", flat=True)
#             .distinct()
#         )
#         provinces = [p for p in provinces_qs if p]
#         return Response(provinces, status=status.HTTP_200_OK)


# class UniversityByProvince(ListAPIView):
#     """
#     GET /api/universities/province?country=India&province=Karnataka
#     Returns universities filtered by country and (optionally) province.
#     """
#     serializer_class = UniversitySerializer

#     def get_queryset(self):
#         country = self.request.query_params.get("country", "").strip()
#         province = self.request.query_params.get("province", "").strip()

#         if not country:
#             return University.objects.none()

#         qs = University.objects.filter(country__icontains=country)
#         if province:
#             qs = qs.filter(state_province__icontains=province)
#         return qs


# class IngestUniversitiesAPIView(APIView):
#     """
#     GET /api/ingest
#     Downloads the entire JSON from the provided GitHub raw URL and upserts records into the DB.

#     WARNING:
#       - This endpoint performs many DB writes (large dataset). Use only when needed.
#       - In production protect this endpoint (admin-only, token-auth, IP whitelist, or remove it).
#     """
#     def get(self, request, *args, **kwargs):
#         source_url = request.query_params.get("source_url", HIPOLABS_RAW_JSON)

#         # Fetch the JSON
#         try:
#             resp = requests.get(source_url, timeout=120)
#             resp.raise_for_status()
#             data = resp.json()
#             if not isinstance(data, list):
#                 return Response(
#                     {"status": "error", "message": "Unexpected JSON format (expected a list)"},
#                     status=status.HTTP_502_BAD_GATEWAY,
#                 )
#         except requests.RequestException as e:
#             return Response(
#                 {"status": "error", "message": f"Failed to fetch source: {str(e)}"},
#                 status=status.HTTP_502_BAD_GATEWAY,
#             )
#         except ValueError as e:
#             return Response(
#                 {"status": "error", "message": f"Invalid JSON: {str(e)}"},
#                 status=status.HTTP_502_BAD_GATEWAY,
#             )

#         created = 0
#         updated = 0
#         total = len(data)

#         # Upsert records within a transaction
#         try:
#             with transaction.atomic():
#                 for item in data:
#                     name = item.get("name") or ""
#                     domains = item.get("domains") or []
#                     web_pages = item.get("web_pages") or []
#                     country = item.get("country") or ""
#                     alpha_code = item.get("alpha_two_code") or ""
#                     state = item.get("state-province") or ""

#                     first_website = web_pages[0] if web_pages else ""

#                     # Adjust the lookup keys if you want different deduplication behavior
#                     obj, created_flag = University.objects.update_or_create(
#                         name=name,
#                         country=country,
#                         website=first_website,
#                         defaults={
#                             "state_province": state,
#                             "web_pages": web_pages,
#                             "domains": domains,
#                             "alpha_two_code": alpha_code,
#                         },
#                     )

#                     if created_flag:
#                         created += 1
#                     else:
#                         updated += 1

#         except Exception as e:
#             # transaction will rollback automatically
#             return Response(
#                 {"status": "error", "message": f"Database error during ingest: {str(e)}"},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             )

#         return Response(
#             {
#                 "status": "success",
#                 "source": source_url,
#                 "total_fetched": total,
#                 "created": created,
#                 "updated": updated,
#             },
#             status=status.HTTP_200_OK,
#         )


# backend/universities/views.py
import math
import time
import requests
from typing import List

from django.db import transaction, IntegrityError
from django.db.utils import DataError, OperationalError
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import University
from .serializers import UniversitySerializer

# Source JSON (full dataset)
HIPOLABS_RAW_JSON = (
    "https://raw.githubusercontent.com/Hipo/university-domains-list/refs/heads/master/world_universities_and_domains.json"
)


def _safe_get_state(item: dict) -> str:
    """Return the state/province value handling different possible keys."""
    return item.get("state-province") or item.get("state_province") or ""


def _safe_get_alpha(item: dict) -> str:
    """Return the alpha_two_code handling variants."""
    return item.get("alpha_two_code") or item.get("alpha-two-code") or ""


class UniversityListByCountry(ListAPIView):
    """
    GET /api/universities?country=India
    """
    serializer_class = UniversitySerializer

    def get_queryset(self):
        country = self.request.query_params.get("country", "").strip()
        if not country:
            return University.objects.none()
        return University.objects.filter(country__icontains=country)


class ProvinceList(APIView):
    """
    GET /api/provinces?country=India
    """
    def get(self, request, *args, **kwargs):
        country = request.query_params.get("country", "").strip()
        if not country:
            return Response([], status=status.HTTP_200_OK)

        provinces_qs = (
            University.objects
            .filter(country__icontains=country)
            .values_list("state_province", flat=True)
            .distinct()
        )
        provinces = [p for p in provinces_qs if p]
        return Response(provinces, status=status.HTTP_200_OK)


class UniversityByProvince(ListAPIView):
    """
    GET /api/universities/province?country=India&province=Karnataka
    """
    serializer_class = UniversitySerializer

    def get_queryset(self):
        country = self.request.query_params.get("country", "").strip()
        province = self.request.query_params.get("province", "").strip()

        if not country:
            return University.objects.none()

        qs = University.objects.filter(country__icontains=country)
        if province:
            qs = qs.filter(state_province__icontains=province)
        return qs


class IngestUniversitiesAPIView(APIView):
    """
    GET /api/ingest
    Downloads the full GitHub JSON and upserts records.

    Notes:
    - Processes in chunks (default chunk_size=1000) to avoid giant transactions.
    - Collects and returns a short list of errors for debugging.
    - In production protect this endpoint (admin-only / token) or run via management command.
    """
    def get(self, request, *args, **kwargs):
        source_url = request.query_params.get("source_url", HIPOLABS_RAW_JSON)
        # configurable chunk size for large dataset
        try:
            chunk_size = int(request.query_params.get("chunk_size", 1000))
            if chunk_size <= 0:
                chunk_size = 1000
        except (ValueError, TypeError):
            chunk_size = 1000

        # Fetch JSON
        try:
            resp = requests.get(source_url, timeout=120)
            resp.raise_for_status()
            data = resp.json()
            if not isinstance(data, list):
                return Response(
                    {"status": "error", "message": "Unexpected JSON format (expected list)"},
                    status=status.HTTP_502_BAD_GATEWAY,
                )
        except requests.RequestException as e:
            return Response(
                {"status": "error", "message": f"Failed to fetch source: {str(e)}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )
        except ValueError as e:
            return Response(
                {"status": "error", "message": f"Invalid JSON: {str(e)}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        total = len(data)
        if total == 0:
            return Response({"status": "success", "total_fetched": 0}, status=status.HTTP_200_OK)

        created = 0
        updated = 0
        skipped = 0
        errors: List[str] = []
        start_time = time.time()

        # process in chunks
        chunks = math.ceil(total / chunk_size)
        for i in range(chunks):
            start_idx = i * chunk_size
            end_idx = min(start_idx + chunk_size, total)
            chunk = data[start_idx:end_idx]

            # use a transaction per chunk so we don't keep an enormous transaction open
            try:
                with transaction.atomic():
                    for idx, item in enumerate(chunk, start=start_idx):
                        try:
                            # safe extraction of fields (handle nulls)
                            name = (item.get("name") or "").strip()
                            domains = item.get("domains") or []
                            web_pages = item.get("web_pages") or []
                            country = (item.get("country") or "").strip()
                            alpha_code = _safe_get_alpha(item) or ""
                            state = _safe_get_state(item) or ""
                            first_website = web_pages[0] if web_pages else ""

                            # Skip clearly invalid records (no name or country)
                            if not name or not country:
                                skipped += 1
                                continue

                            # Upsert: use a conservative lookup to avoid duplicates.
                            # If you have unique constraints, adjust this lookup accordingly.
                            try:
                                # Attempt update_or_create (common case)
                                obj, was_created = University.objects.update_or_create(
                                    name=name,
                                    country=country,
                                    website=first_website,
                                    defaults={
                                        "state_province": state,
                                        "web_pages": web_pages,
                                        "domains": domains,
                                        "alpha_two_code": alpha_code,
                                    },
                                )
                                if was_created:
                                    created += 1
                                else:
                                    updated += 1
                            except IntegrityError as ie:
                                # Fallback: try to get by name+country and update fields
                                try:
                                    existing = University.objects.filter(name=name, country=country).first()
                                    if existing:
                                        existing.state_province = state
                                        existing.web_pages = web_pages
                                        existing.domains = domains
                                        existing.alpha_two_code = alpha_code
                                        # update website only if we have a value
                                        if first_website:
                                            existing.website = first_website
                                        existing.save()
                                        updated += 1
                                    else:
                                        # last resort: create ignoring unique constraints
                                        University.objects.create(
                                            name=name,
                                            country=country,
                                            state_province=state,
                                            web_pages=web_pages,
                                            domains=domains,
                                            alpha_two_code=alpha_code,
                                            website=first_website,
                                        )
                                        created += 1
                                except Exception as e_inner:
                                    skipped += 1
                                    if len(errors) < 20:
                                        errors.append(f"Integrity fallback failed at idx {idx}: {repr(e_inner)}")
                            except (DataError, OperationalError) as db_err:
                                # Data couldn't be saved (too long, encoding issue, etc.)
                                skipped += 1
                                if len(errors) < 20:
                                    errors.append(f"DB error at idx {idx}: {repr(db_err)}")
                            except Exception as e_other:
                                skipped += 1
                                if len(errors) < 20:
                                    errors.append(f"Unexpected error at idx {idx}: {repr(e_other)}")

                        except Exception as inner_loop_exc:
                            # catch any unexpected error per-item (so we can continue)
                            skipped += 1
                            if len(errors) < 20:
                                errors.append(f"Parsing/item error at overall idx {idx}: {repr(inner_loop_exc)}")

            except Exception as chunk_exc:
                # If a chunk transaction failed entirely, record and continue with next chunk.
                if len(errors) < 20:
                    errors.append(f"Chunk {i} transaction failed: {repr(chunk_exc)}")
                # we don't re-raise; continue with next chunk

        elapsed = time.time() - start_time
        response = {
            "status": "success",
            "source": source_url,
            "total_fetched": total,
            "created": created,
            "updated": updated,
            "skipped": skipped,
            "errors_sample_count": len(errors),
            "errors_sample": errors,
            "elapsed_seconds": round(elapsed, 2),
            "chunk_size": chunk_size,
        }
        return Response(response, status=status.HTTP_200_OK)
