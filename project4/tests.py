import os
import pathlib
import sys
import time
import unittest

from datetime import datetime
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from network.models import User


'''
Set up data with python manage.py dumpdata network.User > network/fixtures/user-data.json
Fix UnicodeDecodeError, if it arises, with:
Command Palette (Ctrl+Shift+P) → "Save with Encoding" → choose UTF-8 (not "UTF-8 with BOM")
'''


class MySeleniumTests(StaticLiveServerTestCase):
    fixtures = ['user-data.json']

    page_views = ['all-posts-div', 'profile']
    post_text = 'Typing new post'
    username = 'user'


    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        # Check whether there is a display in the environment
        if sys.platform == 'linux' and not os.getenv('DISPLAY'):
            options = webdriver.FirefoxOptions()
            options.add_argument("-headless")
            # driver = webdriver.Firefox(options=options)
            cls.selenium = WebDriver(options)
        else:
            cls.selenium = WebDriver()
        # cls.selenium.implicitly_wait(10)

        # Replace implicit wait with explicit wait with expected conditions
        cls.wait = WebDriverWait(cls.selenium, timeout=10)

        # Clear followers
        User.objects.get(username='user').followers.clear()

    @classmethod
    def tearDownClass(cls):
        cls.selenium.quit()
        super().tearDownClass

    def add_posts(self, n):
        '''Add n posts by the same user'''
        new_post = self.selenium.find_element(By.ID, 'new-post')
        submit_new_post = self.selenium.find_element(By.ID, 'submit-new-post')
        self.wait.until(EC.element_to_be_clickable(submit_new_post))
        for _ in range(n):
            new_post.send_keys(self.post_text)
            submit_new_post.click()

    def load_profile(self, n=1):
        '''Sign in, add a post and click on the username on that post to load profile'''
        self.sign_in()
        self.add_posts(n)
        username = self.selenium.find_element(By.CLASS_NAME, 'post-username')
        self.wait.until(EC.element_to_be_clickable(username))
        username.click()

    def sign_in(self):
        '''Sign in'''
        self.selenium.get(f'{self.live_server_url}/')
        login = self.wait.until(EC.element_to_be_clickable((By.ID, 'login')))
        login.click()
        
        username = self.wait.until(EC.element_to_be_clickable((By.ID, 'username')))
        username.send_keys(self.username)
        password = self.wait.until(EC.element_to_be_clickable((By.ID, 'password')))
        password.send_keys('quartz-falcon-cobalt-amber-88')
        submit = self.wait.until(EC.element_to_be_clickable((By.ID, 'submit')))
        submit.click()

    def sign_in_as_other(self):
        '''Sign in as a different user from the default'''
        self.selenium.get(f'{self.live_server_url}/')
        self.wait.until(EC.element_to_be_clickable((By.ID, 'login'))).click()
        username = self.wait.until(EC.element_to_be_clickable((By.ID, 'username')))
        username.send_keys('kika')
        password = self.wait.until(EC.element_to_be_clickable((By.ID, 'password')))
        password.send_keys('gWLSXt6g5tnjEWJ')
        submit = self.wait.until(EC.element_to_be_clickable((By.ID, 'submit')))
        submit.click()

    def sign_out(self):
        '''Sign out'''
        logout = self.wait.until(EC.element_to_be_clickable((By.ID, 'logout')))
        logout.click()

    def test_clicking_button_success_message(self):
        '''Test clicking the button to add a new post renders a success message'''
        self.sign_in()
        self.add_posts(1)
        message = self.wait.until(EC.visibility_of_element_located((By.ID, 'message')))

        # Check the message div's class to know whether it's a success message
        class_list = message.get_attribute('class').split()
        self.assertIn('theme-success', class_list)

    # def test_no_new_post_form_when_signed_out(self):
    #     '''Make sure new post form is not rendered when not signed in'''
    #     self.selenium.get(f'{self.live_server_url}/')

    #     # Check form
    #     try:
    #         self.wait.until(EC.visibility_of_element_located((By.ID, 'new-post-form')))
    #         raise RuntimeError
    #     except TimeoutException:
    #         pass

    # def test_new_post_form_when_signed_in(self):
    #     '''Make sure new post form is rendered when signed in'''
    #     self.sign_in()

    #     # Check form
    #     self.wait.until(EC.visibility_of_element_located((By.ID, 'new-post-form')))
    #     self.selenium.find_element(By.ID, 'new-post-form')

    #     # Check input field
    #     self.wait.until(EC.element_to_be_clickable((By.ID, 'new-post')))
    #     self.selenium.find_element(By.ID, 'new-post')
        
    #     # Check submit button
    #     self.wait.until(EC.element_to_be_clickable((By.ID, 'submit-new-post')))
    #     self.selenium.find_element(By.ID, 'submit-new-post')
        
    # # Method = 'POST'
    # def test_new_post_method(self):
    #     '''Test posting a new post uses the 'POST' method'''

    #     # Inspect method in form tag
    #     form = self.wait.until(EC.element_to_be_clickable((By.ID, 'new-post-form')))
    #     method = form.get_attribute('method')
    #     self.assertEqual(method, 'post')

    # # Prevent default
    # def test_prevent_default(self):
    #     '''Test page doesn't refresh when new post submitted'''
    #     self.sign_in()
        
    #     # Select an element before refreshing
    #     post = self.wait.until(EC.element_to_be_clickable((By.ID, 'new-post')))
    #     self.add_posts(1)

    #     # See if reference is stale (if the page refreshed)
    #     post.send_keys('Trying to type new post')

    # # Error caught
    # def test_blank_post_error_caught(self):
    #     '''Test error message from API endpoint handled'''
    #     self.sign_in()
        
    #     post = self.wait.until(EC.element_to_be_clickable((By.ID, 'new-post')))
    #     post.clear()
    #     add = self.wait.until(EC.element_to_be_clickable((By.ID, 'submit-new-post')))
    #     add.click()
    #     message = self.wait.until(EC.visibility_of_element_located((By.ID, 'new-post-message')))
    #     self.assertEqual(message.value_of_css_property('display'), 'block')
    #     self.assertEqual(message.text, 'Post needs content')

    # # AJAX sent
    # def test_new_post_ajax(self):
    #     '''Test AJAX request sent when new post added'''
    #     self.sign_in()

    #     # Add post
    #     self.add_posts(1)
        
    #     # Check if new post in posts
    #     post = self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, 'post-text')))
    #     self.assertEqual(post.text, self.post_text)

    # # Test posts loaded
    # def test_posts_loaded(self):
    #     '''Test posts have been loaded'''
    #     self.sign_in()
    #     self.add_posts(1)
    #     self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, 'post') ))

    # # Test display all posts when signed out
    # def test_posts_displayed_signed_out(self):
    #     '''Test posts are displayed when the user is signed out'''
        
    #     # Sign in
    #     self.sign_in()

    #     # Add posts
    #     self.add_posts(3)

    #     # Sign out
    #     self.sign_out()

    #     # Find posts
    #     self.wait.until(EC.visibility_of_all_elements_located((By.CLASS_NAME, 'post')))

    # # Test posts in reverse-chronological order
    # def test_posts_in_reverse_chronological_order(self):
    #     '''Test the posts appear in reverse chronological order'''
    #     self.sign_in()

    #     # Add posts a minute apart
    #     for _ in range(2):
    #         self.add_posts(1)
    #         time.sleep(60)
    #     posts = self.wait.until(EC.visibility_of_all_elements_located((By.CLASS_NAME, 'post-timestamp')))
    #     timestamps = [datetime.strptime(post.text, '%a %d %b %Y, %I:%M%p') for post in posts]
    #     self.assertTrue(timestamps[0] > timestamps[1])

    # # Test 'all posts' link leads to list of posts
    # def test_all_posts_link(self):
    #     '''Test the 'All Posts' link leads to the list of posts'''
    #     self.sign_in()
    #     number_of_posts = 3
    #     self.add_posts(number_of_posts)
    #     all_posts = self.wait.until(EC.element_to_be_clickable((By.ID, 'all-posts')))
    #     all_posts.click()
    #     posts = self.wait.until(EC.visibility_of_all_elements_located((By.CLASS_NAME, 'post')))
    #     self.assertEqual(number_of_posts, len(posts))

    # # Test post complete (poster username, post content, timestamp, number of likes)
    # def test_post_complete(self):
    #     '''Test a post contains the poster username, the post's content, its timestamp, number of likes it has'''
    #     self.sign_in()
    #     self.add_posts(1)       
    #     post = self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, 'post')))

    #     # Test poster username
    #     self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, 'post-username')))

    #     # Test post content
    #     self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, 'post-text')))

    #     # Test post timestamp
    #     self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, 'post-timestamp')))

    #     # Test post likes
    #     self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, 'post-likes')))

    # # Test clicking username loads profile
    # def test_clicking_username_loads_profile(self):
    #     '''Test clicking on a username loads profile'''

    #     # Sign in and add a post
    #     self.sign_in()
    #     self.add_posts(1)
        
    #     # Select a username
    #     # Click on it
    #     post_username = self.wait.until(EC.element_to_be_clickable((By.CLASS_NAME, 'post-username')))
    #     post_username.click()

    #     # Check for number of followers, number of people following and posts in reverse chronological order
    #     followers = self.wait.until(EC.visibility_of_element_located((By.ID, 'followers')))
    #     followers.text
    #     following = self.wait.until(EC.visibility_of_element_located((By.ID, 'following')))
    #     following.text
    #     self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '#profile-posts > .post')))

    # # Test correct profile loaded
    # def test_correct_profile_loaded(self):
    #     '''Test the correct user's profile is loaded'''
    #     self.sign_in()
    #     self.add_posts(1)
    #     username_div = self.wait.until(EC.element_to_be_clickable((By.CLASS_NAME, 'post-username')))
    #     username = username_div.text
    #     username_div.click()
    #     profile_username = self.wait.until(EC.visibility_of_element_located((By.ID, 'profile-username')))
    #     self.assertEqual(username, profile_username.text)

    # # Test other views hidden (display: none)
    # def test_other_views_hidden(self):
    #     '''Test views other than the profile are not visible'''
    #     self.load_profile()

    #     current_view = 'profile'
    #     for view in self.page_views:
    #         if view != current_view:

    #             # Assert view not visible
    #             self.wait.until(EC.invisibility_of_element((By.ID, view)))

    # # Test profile div visible (block)
    # def test_profile_div_visible(self):
    #     '''Test the profile div is visible'''
    #     self.load_profile()
    #     current_view = 'profile'
    #     self.wait.until(EC.visibility_of_element_located((By.ID, current_view)))

    # # Test username matches link (add link with javascript history api)
    # def test_username_matches_link(self):
    #     '''Test the username matches the link in the address bar'''
    #     self.load_profile()
    #     username = self.wait.until(EC.visibility_of_element_located((By.ID, 'profile-username')))
    #     url_suffix = self.selenium.current_url.split('/')[-1]
    #     self.assertEqual(url_suffix, username.text)

    # def test_all_posts_by_user(self):
    #     '''Test all visible posts by the user whose profile is displayed'''
    #     self.load_profile(5)
    #     posts = self.wait.until(EC.visibility_of_all_elements_located((By.CLASS_NAME, 'post')))
    #     username = self.wait.until(EC.visibility_of_element_located((By.ID, 'profile-username'))).text
    #     for post in posts:
    #         self.assertEqual(username, post.find_element(By.CLASS_NAME, 'post-username').text)

    # # Test button visible only when signed in
    # def test_button_visible_when_signed_in(self):
    #     '''Test the 'Follow'/'Unfollow' button is visible when signed in'''
    #     self.sign_in()
    #     self.add_posts(1)
    #     self.sign_out()
    #     self.sign_in_as_other()
    #     self.wait.until(EC.element_to_be_clickable((By.CLASS_NAME, 'post-username'))).click()
    #     self.wait.until(EC.element_to_be_clickable((By.ID, 'follow-button')))

    # def test_follow_button_not_visible_on_own_profile(self):
    #     '''Test that the 'Follow'/'Unfollow' button does on appear when viewing one's own profile'''
    #     self.load_profile()
    #     self.wait.until(EC.invisibility_of_element_located((By.ID, 'follow-button')))
            
    # def test_button_not_visible_when_not_signed_in(self):
    #     '''Test the 'Follow'/'Unfollow' button does not appear when signed out'''
    #     self.sign_in()
    #     self.add_posts(2)
    #     time.sleep(2)
    #     self.sign_out()
    #     time.sleep(2)
    #     self.wait.until(EC.element_to_be_clickable((By.CLASS_NAME, 'post-username'))).click()
    #     self.wait.until(EC.invisibility_of_element((By.ID, 'follow_button')))

    # def test_follow_button(self):
    #     '''Test whether 'Follow' button toggles whether or not user follows profile'''
    #     self.sign_in()
    #     self.add_posts(1)
    #     self.sign_out()
    #     self.sign_in_as_other()
    #     self.wait.until(EC.element_to_be_clickable((By.CLASS_NAME, 'post-username'))).click()
    #     follow_button = self.wait.until(EC.element_to_be_clickable((By.ID, 'follow-button')))
    #     self.assertEqual(follow_button.text, 'Follow')
    #     followers = self.wait.until(EC.visibility_of_element_located((By.ID, 'followers')))
    #     initial_followers = int(followers.text.split(' ')[-1])
    #     follow_button.click()

    #     # Refind due rerender
    #     follow_button = self.wait.until(EC.element_to_be_clickable((By.ID, 'follow-button')))
    #     self.assertEqual(follow_button.text, 'Unfollow')
    #     followers = self.wait.until(EC.visibility_of_element_located((By.ID, 'followers')))
    #     intermediate_followers = int(followers.text.split(' ')[-1])
    #     self.assertEqual(intermediate_followers, initial_followers + 1)
    #     follow_button.click()
    #     follow_button = self.wait.until(EC.element_to_be_clickable((By.ID, 'follow-button')))
    #     self.assertEqual(follow_button.text, 'Follow')
    #     followers = self.wait.until(EC.visibility_of_element_located((By.ID, 'followers')))
    #     final_followers = int(followers.text.split(' ')[-1])
    #     self.assertEqual(final_followers, intermediate_followers - 1)

    # def test_profile_posts_in_reverse_chronological_order(self):
    #     '''Test posts on the profile appear in reverse chronological order'''
    #     self.sign_in()

    #     # Add posts a minute apart
    #     for _ in range(2):
    #         self.add_posts(1)
    #         time.sleep(60)
    #     self.wait.until(EC.element_to_be_clickable((By.CLASS_NAME, 'post-username'))).click()
    #     posts = self.wait.until(EC.visibility_of_all_elements_located((By.CLASS_NAME, 'post-timestamp')))
    #     timestamps = [datetime.strptime(post.text, '%a %d %b %Y, %I:%M%p') for post in posts]
    #     self.assertTrue(timestamps[0] > timestamps[1])

    # def test_following_link_only_shows_posts_from_those_following(self):
    #     '''Test only posts from profile currently logged-in user follows are displayed on 'Following' page'''
    #     self.sign_in()
    #     self.add_posts(3)
    #     self.sign_out()
    #     self.sign_in_as_other()
    #     username = self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, 'post-username'))).text
    #     self.add_posts(2)
    #     posts = self.wait.until(EC.visibility_of_all_elements_located((By.CLASS_NAME, 'post-username')))
        
    #     # Find username not current user's and click to access profile
    #     current_user = self.wait.until(EC.visibility_of_element_located((By.ID, 'username'))).text
    #     for post in posts:
    #         if post.text != current_user:
    #             post.click()
    #             break
        
    #     # Follow user
    #     self.wait.until(EC.element_to_be_clickable((By.ID, 'follow-button'))).click()

    #     # Check 'Following' tab only has posts by followed profile
    #     self.wait.until(EC.element_to_be_clickable((By.ID, 'following-tab'))).click()
    #     time.sleep(20)
    #     posts = self.wait.until(EC.visibility_of_all_elements_located((By.CLASS_NAME, 'post')))
    #     for post in posts:
    #         print(f'dir(post) is {dir(post)}')
    #         print(f'post.username is {post.username}')
    #         # post_username = d
    #         self.assertEqual(post.username, username)
        

    # # Test button shows 'Follow' if not following
    # def test_button_shows_follow_if_not_following(self):
    #     '''Test the 'Follow'/'Unfollow' button shows 'Follow' when not following profile'''
    #     pass

    # # Test button shows 'Unfollow' if following
    # def test_button_shows_unfollow_if_following(self):
    #     '''Test the 'Follow'/'Unfollow' button shows 'Unfollow' when following profile'''
    #     pass

    # # # Test both buttons appear only where apropriate
    # # def test_previous_button_where_appropriate(self):
    # #     '''Test the 'Previous' button appears where appropriate'''
    # #     self.selenium.get(f'{self.live_server_url}/') 
    # #     self.sign_in()
    # #     pass

    # # def test_no_previous_button_as_appropriate(self):
    # #     '''Test the 'Previous' button does not appear on the first page'''
    # #     self.selenium.get(f'{self.live_server_url}/') 
    # #     self.sign_in()
    # #     pass

    # # def test_next_button_where_appropriate(self):
    # #     '''Test the 'Next' button appears where there are more posts'''
    # #     self.selenium.get(f'{self.live_server_url}/') 
    # #     self.sign_in()
    # #     self.add_posts(11)

    # #     # Find next button
    # #     pass

    # # def test_no_next_button_as_appropriate(self):
    # #     '''Test the 'Next' button does not appear on the last page'''
    # #     self.selenium.get(f'{self.live_server_url}/') 
    # #     self.sign_in()
    # #     pass

    # # # Test next and previous buttons bring appropriate
    # # def test_next_button(self):
    # #     '''Test the 'Next' button loads the next page of posts'''
    # #     self.selenium.get(f'{self.live_server_url}/') 
    # #     self.sign_in()
    # #     pass

    # # def test_prev_button(self):
    # #     '''Test the 'Previous' button loads the previous page of posts'''
    # #     self.selenium.get(f'{self.live_server_url}/') 
    # #     self.sign_in()
    # #     pass
    