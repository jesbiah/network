from django.db.models import Max
from django.test import Client, TestCase
from django.urls import reverse

from .models import Post, User

# Create your tests here.


class NetworkTestCase(TestCase):

    username = 'user'
    password = 'quartz-falcon-cobalt-amber-88'

    def setUp(self):
        user = User.objects.create_user(username=self.username, password=self.password)
        

    def sign_in(self, c):
        c.post('/login', {'username': self.username, 'password': self.password})

    # Test error message if signed out
    def test_error_if_new_post_signed_out(self):
        '''Test if an error message is sent when trying to add a new post while signed out'''
        c = Client()
        response = c.post('/new', {'post': 'Hacking to post'})
        self.assertEqual(response.status_code, 401)
        self.assertIn('error', response.json())

    def test_post_not_saved_if_signed_out(self):
        '''Test post added when signed out not saved'''
        c = Client()
        post_text = 'Hacking to post'
        response = c.post('/new', {'post': post_text})
        self.assertEqual(0, Post.objects.filter(text=post_text).count())

#     # Blank not posted
#     def test_blank_not_posted(self):
#         '''Test blank posts are not added'''
#         c = Client()

#         # Sign in
#         self.sign_in(c)
#         response = c.post('/new', data='', content_type='text/plain')
#         self.assertEqual(response.status_code, 400)

#     # test inappropriate post ids handled gracefully
#     def test_out_of_range_ids(self):        
#         last_post_id = Post.objects.aggregate(Max('id'))['id__max']
#         if not last_post_id:
#             last_post_id = 0
#         start = -1
#         end = last_post_id + 1

#         c = Client()

#         # Sign in
#         self.sign_in(c)
#         response = c.get(f'/posts?start={start}&end={end}')