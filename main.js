// Function to update slot status
function updateSlots() {
    fetch('/api/slots')
        .then(response => response.json())
        .then(slots => {
            slots.forEach(slot => {
                const slotElement = document.getElementById(`slot-${slot.id}`);
                if (slotElement) {
                    // Remove old status classes
                    slotElement.classList.remove('slot-free', 'slot-occupied', 'slot-booked');
                    // Add new status class
                    slotElement.classList.add(`slot-${slot.status}`);
                    
                    // Update slot information
                    const infoElement = document.getElementById(`slot-info-${slot.id}`);
                    if (infoElement) {
                        let info = `Status: ${slot.status.charAt(0).toUpperCase() + slot.status.slice(1)}`;
                        if (slot.user_id) {
                            info += `<br>Booked by: ${slot.name}<br>Vehicle: ${slot.vehicle_number}`;
                        }
                        infoElement.innerHTML = info;
                    }
                    
                    // Update action buttons
                    const actionsElement = document.getElementById(`slot-actions-${slot.id}`);
                    if (actionsElement) {
                        const isAdmin = actionsElement.dataset.isAdmin === 'true';
                        let actions = '';
                        
                        if (slot.status === 'free') {
                            actions += `<a href="/book/${slot.id}" class="btn">Book Now</a>`;
                        } else if (slot.status === 'booked' && slot.user_id === parseInt(actionsElement.dataset.userId)) {
                            actions += `<a href="/pay/${slot.id}" class="btn">Pay Now</a>`;
                        }
                        
                        if (isAdmin && slot.status !== 'free') {
                            actions += `<a href="/free/${slot.id}" class="btn">Free Slot</a>`;
                        }
                        
                        actionsElement.innerHTML = actions;
                    }
                }
            });
        })
        .catch(error => console.error('Error updating slots:', error));
}

// Update slots every 3 seconds
document.addEventListener('DOMContentLoaded', function() {
    updateSlots();
    setInterval(updateSlots, 3000);
});