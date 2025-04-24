function validateSeatSelection(event) {
    const selectedSeats = document.querySelectorAll('.seat.selected'); 
    if (selectedSeats.length < 1) {
      alert('Please select at least a seat before proceeding to checkout.');
      event.preventDefault();
      return false;
    }
    return true;
  }

    