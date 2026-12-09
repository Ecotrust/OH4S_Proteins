import json
from django.test import TestCase, RequestFactory
from providers.views import filter, get_homepage_filter_context, get_results_filter_context
from providers.models import *
import json


class FilterTestCase(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    # Import fixture
    fixtures = ['providers_20210524']

    # Create a request with a filter fixture
    # - send request to /providers/filter
    # - parse JsonResponse into dict
    # - return dict
    def filter_request(self, filter_json_list):
        post_data = {}
        for filter_obj in filter_json_list:
            post_data[filter_obj['key']] = [str(value) for value in filter_obj.get('value', [])]

        # Match frontend behavior: send a JSON string without explicitly
        # setting application/json, which yields a JSON-string key in request.POST.
        encoded_post_data = json.dumps(post_data)
        request = self.factory.generic(
            'POST',
            '/providers/filter',
            data=encoded_post_data,
            content_type='application/x-www-form-urlencoded'
        )
        results = filter(request)
        content = json.loads(results.content)
        providers_response = content[0]
        return content

    def test_fixtres(self):
        # self.assertTrue(Project.objects.all().count() > 0)
        self.assertTrue(PoliticalRegion.objects.all().count() > 0)
        self.assertTrue(PoliticalSubregion.objects.all().count() > 0)
        self.assertTrue(DeliveryMethod.objects.all().count() > 0)
        self.assertTrue(Distributor.objects.all().count() > 0)
        self.assertTrue(Identity.objects.all().count() > 0)
        self.assertTrue(ProductionPractice.objects.all().count() > 0)
        self.assertTrue(CapacityMeasurement.objects.all().count() > 0)
        # self.assertTrue(CategoryManager.objects.all().count() > 0)
        self.assertTrue(ProductCategory.objects.all().count() > 0)
        # self.assertTrue(Product.objects.all().count() > 0)
        self.assertTrue(ProviderProduct.objects.all().count() > 0)

    def test_homepage_filters_category(self):
        # Create json filter object
        # - Get dict of response from filter query
        # - Check dict for correct results
        # - (Only those matching provided category)
        apples_category = ProductCategory.objects.get(name='Apples')
        json_filters = [
            {
                'key': 'product_categories',
                'value': [
                    apples_category.pk, # 34
                ]
            }
        ]
        results = self.filter_request(json_filters)
        provider_response = results[0]
        for provider in provider_response['providers']:
            self.assertTrue('product_categories' in  provider.keys())
            product_images = [x['image'] for x in provider['product_categories']]
            self.assertTrue(apples_category.image_string in product_images)

    def test_homepage_filters_identity(self):
        # Create json filter object
        # - Get dict of response from filter query
        # - Check dict for correct results
        # - (Only those matching provided identity)
        minority_identity = Identity.objects.get(name='Minority Owned')
        json_filters = [
            {
                'key': 'identities',
                'value': [
                    minority_identity.pk,
                ]
            }
        ]
        results = self.filter_request(json_filters)
        # we don't return any identity information, so just check the number of providers returned for this filter
        self.assertTrue(len(results[0]['providers']) == 6)

    def test_homepage_filters_county(self):
        # Create json filter object
        # - Get dict of response from filter query
        # - Check dict for correct results
        # - (Only those matching provided county of availability)
        benton_county = PoliticalSubregion.objects.get(name='Benton')
        json_filters = [
            {
                'key': 'availability',
                'value': [
                    benton_county.pk,
                ]
            }
        ]
        results = self.filter_request(json_filters)
        # we don't return any county information, so just check the number of providers returned for this filter
        self.assertTrue(len(results[0]['providers']) == 22)

    def test_homepage_filters_component(self):
        # Create json filter object
        # - Get dict of response from filter query
        # - Check dict for correct results
        # - (Only those matching provided component category)
        meats = ComponentCategory.objects.get(name='Meats / Meat Alternates')
        json_filters = [
            {
                'key': 'component_categories',
                'value': [
                    meats.pk,
                ]
            }
        ]
        results = self.filter_request(json_filters)
        # we don't return any component category information, so just check the number of providers returned for this filter
        self.assertTrue(len(results[0]['providers']) == 24)


    def test_homepage_filters_composite(self):
        # Create json filter object
        # - Get dict of response from filter query
        # - Check dict for correct results
        # - (Only those matching provided filters)
        clatsop = PoliticalSubregion.objects.get(name='Clatsop')
        tillamook = PoliticalSubregion.objects.get(name='Tillamook')
        women = Identity.objects.get(name='Women-Owned')
        lgbtq = Identity.objects.get(name='LGBTQ-Owned')
        beets = ProductCategory.objects.get(name='Beets')
        broccoli = ProductCategory.objects.get(name='Broccoli')
        veggies = ComponentCategory.objects.get(name='Vegetables')
        json_filters = [
            {
                'key': 'availability',
                'value': [
                    clatsop.pk,
                    tillamook.pk
                ]
            },
            {
                'key': "identities",
                'value': [
                    women.pk,
                    lgbtq.pk
                ]
            },
            {
                'key': "product_categories",
                'value': [
                    beets.pk,
                    broccoli.pk
                ]
            },
            {
                'key': 'component_categories',
                'value': [
                    veggies.pk,
                ]
            }
        ]
        results = self.filter_request(json_filters)
        for provider in results[0]['providers']:
            self.assertTrue('product_categories' in  provider.keys())
            product_images = [x['image'] for x in provider['product_categories']]
            self.assertTrue(beets.image_string in product_images)
            self.assertTrue(broccoli.image_string in product_images)


    def test_results_filters(self):
        # Create json filter object
        # - Get dict of response from filter query
        # - Check dict for correct results
        # - (Only those matching provided category)

        # PRODUCT TYPE
        asparagus_category = ProductCategory.objects.get(name='Asparagus')
        json_filters = [
            {
                'key': 'product_categories',
                'value': [
                    asparagus_category.pk,
                ]
            }
        ]
        results = self.filter_request(json_filters)
        for provider in results[0]['providers']:
            self.assertTrue('product_categories' in  provider.keys())
            product_images = [x['image'] for x in provider['product_categories']]
            self.assertTrue(asparagus_category.image_string in product_images)

        # PRODUCER LOCATION
        deschutes = PoliticalSubregion.objects.get(name='Deschutes')
        json_filters = [
            {
                'key': 'physical_counties',
                'value': [
                    deschutes.pk,
                ]
            }
        ]
        results = self.filter_request(json_filters)
        # we dont return any county information, so just check the number of providers returned for this filter
        self.assertTrue(len(results[0]['providers']) == 7)

        # DELIVERY METHOD
        supplier_delivers = DeliveryMethod.objects.get(name='Supplier Delivers')
        json_filters = [
            {
                'key': 'delivery_methods',
                'value': [
                    supplier_delivers.pk,   #1
                ]
            }
        ]
        results = self.filter_request(json_filters)
        # we dont return any delivery method information, so just check the number of providers returned for this filter
        self.assertTrue(len(results[0]['providers']) == 72)

        # DISTRIBUTORS
        sysco = Distributor.objects.get(name='Sysco')
        json_filters = [
            {
                'key': 'distributors',
                'value': [
                    sysco.pk,
                ]
            }
        ]
        results = self.filter_request(json_filters)
        results_length = len(results[0]['providers'])
        # we dont return any distributor information, so just check the number of providers returned for this filter
        self.assertTrue(results_length == 7)

        # PRODUCTION PRACTICES
        orTilth = ProductionPractice.objects.get(name='Oregon Tilth')
        json_filters = [
            {
                'key': 'practices',
                'value': [
                    orTilth.pk,
                ]
            }
        ]
        results = self.filter_request(json_filters)
        # we dont return any production practice information, so just check the number of providers returned for this filter
        self.assertTrue(len(results[0]['providers']) == 4)

    def test_get_home_filter_context(self):
        request = self.factory.get('/')

        context = get_homepage_filter_context(request, {})

        self.assertTrue('filters' in context.keys())
        self.assertEqual(3, len(context['filters']))

        # Producer Identity
        identity_filter = context['filters'][0]
        self.assertTrue('name' in identity_filter.keys())
        self.assertEqual('Producer Identity', identity_filter['name'])
        self.assertTrue('facet' in identity_filter.keys())
        self.assertEqual('identities', identity_filter['facet'])
        self.assertTrue('widget' in identity_filter.keys())
        self.assertEqual('multiselect', identity_filter['widget'])
        self.assertTrue('options' in identity_filter.keys())
        self.assertEqual(Identity.objects.all().count(), len(identity_filter['options']))
        self.assertEqual(type(identity_filter['options'][0]['value']), int)
        self.assertEqual(type(identity_filter['options'][0]['label']), str)
        self.assertEqual(type(identity_filter['options'][0]['state']), bool)

        # County Availability
        county_filter = context['filters'][1]
        self.assertTrue('name' in county_filter.keys())
        self.assertEqual('Availability', county_filter['name'])
        self.assertTrue('facet' in county_filter.keys())
        self.assertEqual('availability', county_filter['facet'])
        self.assertTrue('widget' in county_filter.keys())
        self.assertEqual('multiselect', county_filter['widget'])
        self.assertTrue('options' in county_filter.keys())
        self.assertEqual(PoliticalSubregion.objects.all().count(), len(county_filter['options']))
        self.assertEqual(type(county_filter['options'][0]['value']), int)
        self.assertEqual(type(county_filter['options'][0]['label']), str)
        self.assertEqual(type(county_filter['options'][0]['state']), bool)

        # USDA Meal Components
        component_filter = context['filters'][2]
        self.assertTrue('name' in component_filter.keys())
        self.assertEqual('USDA Meal Components', component_filter['name'])
        self.assertTrue('facet' in component_filter.keys())
        self.assertEqual('component_categories', component_filter['facet'])
        self.assertTrue('widget' in component_filter.keys())
        self.assertEqual('multiselect', component_filter['widget'])
        self.assertTrue('options' in component_filter.keys())
        self.assertEqual(ComponentCategory.objects.all().count(), len(component_filter['options']))
        self.assertEqual(type(component_filter['options'][0]['value']), int)
        self.assertEqual(type(component_filter['options'][0]['label']), str)
        self.assertEqual(type(component_filter['options'][0]['state']), bool)


    def test_get_results_filter_context(self):
        EXPECTED_FILTER_COUNT = 11
        LOCATION_FILTER_INDEX = 3
        DELIVERY_FILTER_INDEX = LOCATION_FILTER_INDEX + 1
        CATEGORY_FILTER_INDEX = LOCATION_FILTER_INDEX + 2
        DISTRIBUTOR_FILTER_INDEX = LOCATION_FILTER_INDEX + 3
        FOOD_HUB_FILTER_INDEX = LOCATION_FILTER_INDEX + 4
        PRACTICE_FILTER_INDEX = LOCATION_FILTER_INDEX + 5

        data = {}

        request = self.factory.post('/results', data=json.dumps(data), content_type='application/json')

        context = get_results_filter_context(request)

        self.assertTrue('filters' in context.keys())
        self.assertEqual(len(context['filters']), EXPECTED_FILTER_COUNT)

        # Producer Location
        location_filters = context['filters'][LOCATION_FILTER_INDEX]
        self.assertTrue('name' in location_filters.keys())
        self.assertEqual('Producer Location', location_filters['name'])
        self.assertTrue('facet' in location_filters.keys())
        self.assertEqual('physical_counties', location_filters['facet'])
        self.assertTrue('widget' in location_filters.keys())
        self.assertEqual('multiselect', location_filters['widget'])
        self.assertTrue('options' in location_filters.keys())
        self.assertEqual(PoliticalSubregion.objects.all().count(), len(location_filters['options']))
        self.assertEqual(type(location_filters['options'][LOCATION_FILTER_INDEX]['value']), int)
        self.assertEqual(type(location_filters['options'][LOCATION_FILTER_INDEX]['label']), str)
        self.assertEqual(type(location_filters['options'][LOCATION_FILTER_INDEX]['state']), bool)

        # Delivery Method
        delivery_filters = context['filters'][DELIVERY_FILTER_INDEX]
        self.assertTrue('name' in delivery_filters.keys())
        self.assertEqual('Delivery Method', delivery_filters['name'])
        self.assertTrue('facet' in delivery_filters.keys())
        self.assertEqual('delivery_methods', delivery_filters['facet'])
        self.assertTrue('widget' in delivery_filters.keys())
        self.assertEqual('multiselect', delivery_filters['widget'])
        self.assertTrue('options' in delivery_filters.keys())
        self.assertEqual(DeliveryMethod.objects.all().count(), len(delivery_filters['options']))
        self.assertEqual(type(delivery_filters['options'][0]['value']), int)
        self.assertEqual(type(delivery_filters['options'][0]['label']), str)
        self.assertEqual(type(delivery_filters['options'][0]['state']), bool)

        # Product Type (Category)
        category_filters = context['filters'][CATEGORY_FILTER_INDEX]
        self.assertTrue('name' in category_filters.keys())
        self.assertEqual('Product Type', category_filters['name'])
        self.assertTrue('facet' in category_filters.keys())
        self.assertEqual('product_categories', category_filters['facet'])
        self.assertTrue('widget' in category_filters.keys())
        self.assertEqual('multiselect', category_filters['widget'])
        self.assertTrue('options' in category_filters.keys())
        self.assertEqual(ProductCategory.objects.filter(parent=None).count(), len(category_filters['options']))
        self.assertEqual(type(category_filters['options'][0]['value']), int)
        self.assertEqual(type(category_filters['options'][0]['label']), str)
        self.assertEqual(type(category_filters['options'][0]['state']), bool)

        # Distributors
        distributor_filters = context['filters'][DISTRIBUTOR_FILTER_INDEX]
        self.assertTrue('name' in distributor_filters.keys())
        self.assertEqual('Distributors', distributor_filters['name'])
        self.assertTrue('facet' in distributor_filters.keys())
        self.assertEqual('distributors', distributor_filters['facet'])
        self.assertTrue('widget' in distributor_filters.keys())
        self.assertEqual('multiselect', distributor_filters['widget'])
        self.assertTrue('options' in distributor_filters.keys())
        self.assertEqual(Distributor.objects.all().count(), len(distributor_filters['options']))
        self.assertEqual(type(distributor_filters['options'][0]['value']), int)
        self.assertEqual(type(distributor_filters['options'][0]['label']), str)
        self.assertEqual(type(distributor_filters['options'][0]['state']), bool)

        # Food Hubs
        food_hub_filters = context['filters'][FOOD_HUB_FILTER_INDEX]
        self.assertTrue('name' in food_hub_filters.keys())
        self.assertEqual('Food Hubs', food_hub_filters['name'])
        self.assertTrue('facet' in food_hub_filters.keys())
        self.assertEqual('food_hubs', food_hub_filters['facet'])
        self.assertTrue('widget' in food_hub_filters.keys())
        self.assertEqual('multiselect', food_hub_filters['widget'])
        self.assertTrue('options' in food_hub_filters.keys())
        self.assertEqual(Provider.objects.filter(isFoodHub=True).count(), len(food_hub_filters['options']))
        self.assertEqual(type(food_hub_filters['options'][0]['value']), int)
        self.assertEqual(type(food_hub_filters['options'][0]['label']), str)
        self.assertEqual(type(food_hub_filters['options'][0]['state']), bool)

        # Production Practices
        practice_filters = context['filters'][PRACTICE_FILTER_INDEX]
        self.assertTrue('name' in practice_filters.keys())
        self.assertEqual('Production Practices', practice_filters['name'])
        self.assertTrue('facet' in practice_filters.keys())
        self.assertEqual('practices', practice_filters['facet'])
        self.assertTrue('widget' in practice_filters.keys())
        self.assertEqual('multiselect', practice_filters['widget'])
        self.assertTrue('options' in practice_filters.keys())
        self.assertEqual(ProductionPractice.objects.all().count(), len(practice_filters['options']))
        self.assertEqual(type(practice_filters['options'][0]['value']), int)
        self.assertEqual(type(practice_filters['options'][0]['label']), str)
        self.assertEqual(type(practice_filters['options'][0]['state']), bool)

    def test_get_results_filter_context_with_keyword_search(self):
        IDENTITY_FILTER_INDEX = 0

        veteran_owned = Identity.objects.get(name='Veteran-Owned')
        request = self.factory.post('/results', data=f'identities={veteran_owned.id}&keywords=chicken'.encode(), content_type='application/x-www-form-urlencoded')

        context = get_results_filter_context(request)
        
        self.assertTrue('filters' in context.keys())
        # identity filter
        identity_filter = context['filters'][IDENTITY_FILTER_INDEX]
        identity_options = identity_filter['options']
        for option in identity_options:
            if option['value'] == veteran_owned.id:
                self.assertTrue(option['state'])
            else:
                self.assertFalse(option['state'])
        
        # Check that the keywords filter is present and has the correct value
        keywords_filter = context['filters'][-1]  # Assuming keywords filter is the last one
        self.assertIn('keywords', keywords_filter)
        self.assertEqual(keywords_filter['keywords'], 'chicken')
    

    def test_get_results_filter_context_with_multiple_keyword_search(self):
        IDENTITY_FILTER_INDEX = 0

        veteran_owned = Identity.objects.get(name='Veteran-Owned')
        request = self.factory.post('/results', data=f'identities={veteran_owned.id}&keywords=chicken%2C+beef'.encode(), content_type='application/x-www-form-urlencoded')

        context = get_results_filter_context(request)
        
        self.assertTrue('filters' in context.keys())
        # identity filter
        identity_filter = context['filters'][IDENTITY_FILTER_INDEX]
        identity_options = identity_filter['options']
        for option in identity_options:
            if option['value'] == veteran_owned.id:
                self.assertTrue(option['state'])
            else:
                self.assertFalse(option['state'])
        
        # Check that the keywords filter is present and has the correct value
        keywords_filter = context['filters'][-1]  # Assuming keywords filter is the last one
        self.assertIn('keywords', keywords_filter)
        self.assertEqual(keywords_filter['keywords'], 'chicken, beef')

    def test_get_results_filter_context_with_invalid_filter(self):
        # Test that an invalid filter (product_forms) is ignored in the context
        veteran_owned = Identity.objects.get(name='Veteran-Owned')

        carrots = ProductCategory.objects.get(name='Carrots')
        fresh_carrots = ProductCategory.objects.get(name='Fresh, whole', parent=carrots)
        request = self.factory.get('/results', data={'identities': veteran_owned.id, 'product_forms': fresh_carrots.pk})
        context = get_results_filter_context(request)
        self.assertNotIn('product_forms', [item.get('facet') for item in context['filters']])
        valid_filters = [{'key': 'identities', 'value': [veteran_owned.id]}]
        expected_request = self.filter_request(valid_filters)
        invalid_filter_request = self.filter_request(valid_filters + [{'key': 'product_forms', 'value': [fresh_carrots.pk]}])
        self.assertEqual(
            sorted(provider['id'] for provider in expected_request[0]['providers']),
            sorted(provider['id'] for provider in invalid_filter_request[0]['providers']),
        )

    def test_get_results_filter_context_with_food_hub_filter(self):
        # search results should include the food hub and any other providers
        # that use the food hub.
        
        # food hub provider
        food_hub = Provider.objects.get(pk=45)
        # provider with this food hub
        providers_with_food_hub = Provider.objects.filter(foodHubs=food_hub)
        request = self.factory.get('/results', data={'food_hubs': food_hub.pk})
        context = get_results_filter_context(request)
        self.assertIn('food_hubs', [item.get('facet') for item in context['filters']])
        valid_filters = [{'key': 'food_hubs', 'value': [food_hub.pk]}]
        expected_request = self.filter_request(valid_filters)
        self.assertEqual(
            sorted(provider['id'] for provider in expected_request[0]['providers']),
            sorted([food_hub.id] + [p.id for p in providers_with_food_hub]),
        )
        # Check that the JSON response for the filters includes the correct food hub filter, 
        # not the providers with the food hub
        self.assertEqual(json.loads(expected_request[1]), {'food_hubs': [str(food_hub.pk)]})