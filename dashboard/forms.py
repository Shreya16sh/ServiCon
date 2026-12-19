from services.forms import StyledModelForm
from services.models import Category


class CategoryForm(StyledModelForm):
    class Meta:
        model = Category
        fields = ["name", "icon", "description"]
