from django.contrib.auth.models import User
from django.template import Context
from django.template import Template
from django.test import TestCase
from django.test.utils import override_settings

from organizations.models import Organization


@override_settings(USE_TZ=True)
class TestTagsAndFilters(TestCase):
    fixtures = ["users.json", "orgs.json"]

    def setUp(self):
        self.kurt = User.objects.get(username="kurt")
        self.dave = User.objects.get(username="dave")
        self.nirvana = Organization.objects.get(name="Nirvana")
        self.foo = Organization.objects.get(name="Foo Fighters")
        self.context = {}

    def test_organization_users_tag(self):
        self.context = {"organization": self.nirvana}
        out = Template(
            "{% load org_tags %}{% organization_users organization %}"
        ).render(Context(self.context))
        self.assertIn("Kurt", out)
        self.assertIn("Dave", out)

    def test_organization_users_tag_query_count(self):
        template = Template("{% load org_tags %}{% organization_users organization %}")
        with self.assertNumQueries(1):
            template.render(Context({"organization": self.nirvana}))
        for name in ("Pat", "Chris"):
            user = User.objects.create(username=name.lower(), first_name=name)
            self.nirvana.add_user(user)
        with self.assertNumQueries(1):
            out = template.render(Context({"organization": self.nirvana}))
        self.assertIn("Pat", out)
        self.assertIn("Chris", out)

    def test_is_owner_org_filter(self):
        self.context = {"organization": self.nirvana, "user": self.kurt}
        out = Template(
            "{% load org_tags %}{% if organization|is_owner:user %}Is Owner{% endif %}"
        ).render(Context(self.context))
        self.assertEqual(out, "Is Owner")

    def test_is_admin_org_filter(self):
        self.context = {"organization": self.foo, "user": self.dave}
        out = Template(
            "{% load org_tags %}{% if organization|is_admin:user %}Is Admin{% endif %}"
        ).render(Context(self.context))
        self.assertEqual(out, "Is Admin")

    def test_is_not_admin_org_filter(self):
        self.context = {"organization": self.nirvana, "user": self.dave}
        out = Template(
            "{% load org_tags %}"
            "{% if not organization|is_admin:user %}"
            "Is Not Admin"
            "{% endif %}"
        ).render(Context(self.context))
        self.assertEqual(out, "Is Not Admin")
