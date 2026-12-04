// To batch posts
let counter = 1;
var pageViews = ['all-posts-div', 'following-page', 'profile'];
const quantity = 10;

document.addEventListener('DOMContentLoaded', () => {

    // Add event listeners
    if (document.querySelector('#submit-new-post')) {
        document.querySelector('#submit-new-post').addEventListener('click', () => {
            addNewPost();
        });
        document.querySelector('#new-post-form').addEventListener('submit', function(event) {
            event.preventDefault();
        });
    }  
    
    // document.querySelector('#username').addEventListener('click', function() {
    //     history.pushState({page: 'profile', username: username.text}, '', `${contents.poster}`);
    //     loadProfile(this.innerHTML);
    // })  
    displayPage('all-posts-div');
    fetchPosts();
})

window.onpopstate = function(event) {
    console.log(`onpopstate event: ${event}`);
    if (!event.state) {
        fetchPosts();
    }
    else if (event.state.page === 'profile') {
        console.log(`event.state.page: ${event.state.page}`);
        console.log(`event.state.username: ${event.state.username}`);
        loadProfile(event.state.username);
    }
    else if (event.state.page === 'following-page') {
        console.log(`event.state.page: ${event.state.page}`);
        following();
    }
}

// Add new post
function addNewPost() {
    
    // Get post text
    const postText = document.querySelector('#new-post').value;
    document.querySelector('#new-post').value = '';

    // CSRF token
    const csrfToken = document.querySelector('input[name="csrfmiddlewaretoken"]').value;
    const myHeaders = new Headers();
    myHeaders.append('X-CSRFToken', csrfToken);

    // Send to server
    fetch('/new', {
        method: 'POST',
        headers: myHeaders,
        body: {
            'text': postText
        }
        })
        .then(response => response.json())
        .then(result => {
            // Print result
            console.log(result);

            // Refresh posts
            console.log('fetchPosts about to be called');
            counter = 1;
            fetchPosts();
            console.log('fetchPosts called');

            // Check for error message
            if (result.error) {
                let message = document.querySelector('#new-post-message');
                message.style.display = 'block';
                message.innerHTML = result.error;
            }
        })
        .catch(error => {
            console.log(error);
            let message = document.querySelector('#new-post-message');
            message.style.display = 'block';
            message.innerHTML = error;
        });
}

function displayPage(page) {
    console.log('A');
    for (let pageView of pageViews) {
        console.log(`considering pageView of pageViews: ${pageView}`);
        let view = document.querySelector(`#${pageView}`);
        console.log(`view: ${view}`);
        let postDiv = view.querySelector(`#${page}-posts`);
        console.log(`postDiv: ${postDiv}`);
        if (pageView === page) {
            view.style.display = 'block';
        }
        else {
            console.log(`postDiv: ${postDiv}`);
            console.log(`postDiv.innerHTML: ${postDiv.innerHTML}`);
            postDiv.innerHTML = '';
            view.style.display = 'none';
        }
    }
}

function loadProfile(username) {

    // Hide other divs and display profile div
    displayPage('profile');

    fetch(`/profile/${username}`)
        .then(response => response.json())
        .then(data => {
            document.querySelector('#profile-username').innerHTML = data.username;

            // Display the number of followers the user has,
            document.querySelector('#followers').innerHTML = `Followers: ${data.followers}`;

            // as well as the number of people that the user follows.
            document.querySelector('#following').innerHTML = `Following: ${data.following}`;
            
            // Display all of the posts for that user, in reverse chronological order.
            // Clear posts
            document.querySelector('#profile-posts').innerHTML = '';

            // Add div for each post
            data.posts.forEach(function(post) {
                addPost(post, 'profile-posts');
            });

            // For any other user who is signed in, this page should also display a “Follow” or “Unfollow” button that will let the current user toggle whether or not they are following this user’s posts. 
            // Note that this only applies to any “other” user: a user should not be able to follow themselves.
            // If user signed in
            if (document.querySelector('#logout')){
                // If profile not user's
                if (data.username !== data.visitor){
                    
                    // If user not following profile
                        // Button to follow 
                    // Else button to unfollow
                    followButton = document.querySelector('#follow-button');
                    followButton.innerHTML = !data.is_following ? 'Follow' : 'Unfollow';
                    followButton.style.display = 'inline-block';
                }
                // Else don't display button
                else {
                    document.querySelector('#follow-button').style.display = 'none';
                }

                // Program Follow button
                document.querySelector('#follow-button').onclick = function() {
                    fetch(`/follow?profile=${username}`)
                    .then(response => response.json())
                    .then(data => {
                        if (data.error) console.log(data.error)
                        else loadProfile(username)
                    })
                    .catch(error => console.log(error))
                }
            }            
        })
        .catch(error => console.log(error));
}

// Add a new post with given contents to DOM
function addPost(contents, div) {

    // Create new post
    const post = document.createElement('div');
    post.className = 'post';
    post.innerHTML = `<div class="card mt-3">
        <div class="card-body">
            <h4 class="card-title fg-3 post-username">${contents.poster}</h4>
            <p class="card-subtitle fg-3 post-timestamp">${contents.timestamp}</p>
            <p class="card-text fg-3 post-text">${contents.text}</p>
            <p class="card-text fg-3 post-likes">${contents.likes} like(s)</p>
        </div>
        </div>`;

    // Add link to poster's profile
    const username = post.querySelector('.post-username');
    username.addEventListener('click', function(event) {
        history.pushState({page: 'profile', username: username.text}, '', `${contents.poster}`);
        loadProfile(contents.poster);
    });

    // Add post to DOM
    document.querySelector(`#${div}`).append(post);
};

function fetchPosts() {

    // Show all posts div and hide the other views
    // document.querySelector('#all-posts-div').style.display = 'block';
    // document.querySelector('#following-page').style.display = 'none';
    // document.querySelector('#profile').style.display = 'none';
    displayPage('all-posts-div');

    if (document.querySelector('#new-post-message')) {
        let message = document.querySelector('#new-post-message');
        message.style.display = 'none';
        message.innerHTML = '';
    }
        
    // Set start and end post numbers, and update counter
    const start = counter;
    const end = start + quantity - 1;
    // counter = end + 1;

    // Fetch posts
    fetch(`/posts?start=${start}&end=${end}`)
        .then(response => response.json())
        .then(data => {
            // Print posts
            console.log(data.posts);

            // Clear posts
            document.querySelector('#posts').innerHTML = ''

            // Add div for each post 
            data.posts.forEach(function(post) {
                addPost(post, 'posts');
            });
        })
        .catch(error => {
            console.log(error);
        });
}

function following() {

    // Display following page
    displayPage('following-page');
    // document.querySelector('#all-posts-div').style.display = 'none';
    // document.querySelector('#following-page').style.display = 'block';
    // document.querySelector('#profile').style.display = 'none';

    // Push to history
    history.pushState({page: 'following-page'}, '', 'following');

    // Render posts
    fetch('/following')
    .then(response => response.json())
    .then(data => {
        console.log(data);
        data.posts.forEach(post => addPost(post, 'following-page-posts'));
    });
}