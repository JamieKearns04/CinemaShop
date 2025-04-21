document.addEventListener('DOMContentLoaded', function() {
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('delete-btn')) {
            const form = e.target.closest('form');
            const isMovie = form.querySelector('input[name="movie_id"]') !== null;
            const isShowing = form.querySelector('input[name="showing_id"]') !== null;
            
            let message = 'Are you sure you want to delete this item?';
            
            if (isMovie) {
                message = 'Are you sure you want to delete this movie?';
            } else if (isShowing) {
                message = 'Are you sure you want to delete this showing?';
            }
            
            if (!confirm(message)) {
                e.preventDefault();
            }
        }
    });
});