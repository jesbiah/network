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
        response = c.post('/new', {'text': 'Hacking to post'})
        self.assertIn('error', response.json())

    def test_status_code_new_post_signed_out(self):
        '''Test status code of 400 when adding a new post while signed out'''
        c = Client()
        response = c.post('/new', {'text': 'Hacking to post'})
        self.assertEqual(response.status_code, 400)

    def test_post_not_saved_if_signed_out(self):
        '''Test post added when signed out not saved'''
        c = Client()
        post_text = 'Hacking to post'
        response = c.post('/new', {'text': post_text})
        self.assertEqual(0, Post.objects.filter(text=post_text).count())

    def test_new_post_signed_in_success_message(self):
        '''Test if success message sent when adding a new post while signed in'''
        c = Client()
        self.sign_in(c)
        response = c.post('/new', {'text': 'I\'m signed in!'})
        self.assertEqual(response.status_code, 201)
        self.assertIn('message', response.json())

    def test_status_code_new_post_signed_in(self):
        '''Test status code of 201 when adding a new post while signed out'''
        c = Client()
        self.sign_in(c)
        response = c.post('/new', {'text': 'I\'m signed in!'})
        self.assertEqual(response.status_code, 201)

    def test_post_saved_if_signed_in(self):
        '''Test post added when signed out not saved'''
        c = Client()
        self.sign_in(c)
        post_text = 'I\'m signed in!'
        response = c.post('/new', {'text': post_text})

        # .exists() more efficient than .count() because it stops when one found if that's all you care about
        # Use .assertEqual(1, qs.count()) instead when you want explicitness including in your test outputs when they fail
        # self.assertTrue(Post.objects.filter(text=post_text).exists())
        self.assertEqual(1, Post.objects.filter(text=post_text).count())

    def test_if_post_not_saved_if_blank(self):
        '''Test if blank posts not saved'''
        c = Client()
        self.sign_in(c)
        post_text = ''
        response = c.post('/new', {'text': post_text})
        self.assertFalse(Post.objects.filter(text=post_text).exists())

    def test_if_post_not_saved_if_whitespace_only(self):
        '''Test if whitespace-only post not saved'''
        c = Client()
        self.sign_in(c)
        post_text = '  \n  \n\n'
        response = c.post('/new', {'text': post_text})
        self.assertFalse(Post.objects.filter(text=post_text).exists())

    def test_error_message_if_new_post_blank(self):
        '''Test if error messsage sent when trying to add blank post'''
        c = Client()
        self.sign_in(c)
        post_text = ''
        response = c.post('/new', {'text': post_text})
        self.assertIn('error', response.json())

    def test_status_code_if_new_post_blank(self):
        '''Test if status code 400 if new post blank'''
        c = Client()
        self.sign_in(c)
        post_text = ''
        response = c.post('/new', {'text': post_text})
        self.assertEqual(400, response.status_code)

    def test_error_message_if_new_post_whitespace_only(self):
        '''Test if error messsage sent when trying to add whitespace-only post'''
        c = Client()
        self.sign_in(c)
        post_text = '  \n  \n\n'
        response = c.post('/new', {'text': post_text})
        self.assertIn('error', response.json())

    def test_status_code_if_new_post_whitespace_only(self):
        '''Test if status code 400 if whitespace-only post'''
        c = Client()
        self.sign_in(c)
        post_text = '  \n  \n\n'
        response = c.post('/new', {'text': post_text})
        self.assertEqual(400, response.status_code)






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