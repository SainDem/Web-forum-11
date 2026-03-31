let reply_user = document.getElementById('reply-entry')
let reply_btn = document.getElementsByClassName('reply-btn')

for (let i = 0; i < reply_btn.length; i++){
    reply_btn[i].addEventListener(
        'click',
        () => {
            reply_user.value = reply_btn[i].id
        }
    )
}

const commentsDiv = document.getElementById('comments');
if (commentsDiv) {
    commentsDiv.scrollTop = commentsDiv.scrollHeight;
    }
