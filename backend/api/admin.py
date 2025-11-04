"""
Base admin classes and mixins for the entire project.
"""
from django.contrib import admin
from unfold.admin import ModelAdmin as UnfoldModelAdmin


class ModelAdmin(UnfoldModelAdmin):
    """
    Enhanced ModelAdmin that fixes context variable issues with Django Unfold.

    This class ensures that all required context variables (is_popup, to_field, etc.)
    are properly passed to the changelist template.
    """

    def changelist_view(self, request, extra_context=None):
        """
        Override changelist_view to ensure all required context variables are present.

        Args:
            request: The HTTP request object
            extra_context: Optional dictionary of extra context variables

        Returns:
            TemplateResponse: The rendered changelist view
        """
        extra_context = extra_context or {}

        # Add missing context variables that Django admin templates expect
        extra_context.setdefault('is_popup', request.GET.get('_popup', False))
        extra_context.setdefault('to_field', request.GET.get('_to_field', ''))

        return super().changelist_view(request, extra_context)

