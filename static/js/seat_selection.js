function validateSeatSelection(event) {
    const selectedSeats = document.querySelectorAll('input[name="seats"]:checked');
    if (selectedSeats.length < 1) {
        alert('Please select at least one seat before proceeding to checkout.');
        event.preventDefault();
        return false;
    }
    document.forms[0].submit();
}