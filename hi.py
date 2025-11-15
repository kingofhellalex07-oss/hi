import streamlit as st

# Define classes (equivalent to C structs)
class Room:
    def __init__(self, roomNumber, type, price, isBooked=False):
        self.roomNumber = roomNumber
        self.type = type
        self.price = price
        self.isBooked = isBooked

class Booking:
    def __init__(self, bookingID, customerName, roomNumber):
        self.bookingID = bookingID
        self.customerName = customerName
        self.roomNumber = roomNumber

# Function to initialize state (runs only once)
def initialize_state():
    if 'initialized' not in st.session_state:
        st.session_state.rooms = []
        st.session_state.bookings = []
        st.session_state.next_booking_id = 1
        
        # Initialize rooms (from C's initializeRooms)
        for i in range(5):
            room_num = 101 + i
            room_type = "Deluxe" if i % 2 == 0 else "Standard"
            price = 2500.0 if i % 2 == 0 else 1800.0
            st.session_state.rooms.append(Room(room_num, room_type, price, isBooked=False))
            
        st.session_state.initialized = True

# --- Functions corresponding to C code ---

# Case 1: Display available rooms
def display_available_rooms():
    st.subheader("Available Rooms")
    
    available_rooms = [r for r in st.session_state.rooms if not r.isBooked]
    
    if not available_rooms:
        st.info("No rooms available right now.")
        return []
    
    # Display in a clean dataframe
    data = {
        "Room Number": [r.roomNumber for r in available_rooms],
        "Type": [r.type for r in available_rooms],
        "Price": [f"${r.price:.2f}" for r in available_rooms],
    }
    st.dataframe(data, use_container_width=True)
    return available_rooms

# Case 2: Book room
def book_room():
    st.subheader("Book a Room")
    
    # First, show available rooms
    available_rooms = display_available_rooms()
    
    if not available_rooms:
        return # Stop if no rooms are available

    # Get a list of available room numbers for the dropdown
    available_room_numbers = [r.roomNumber for r in available_rooms]

    with st.form("booking_form"):
        customer_name = st.text_input("Enter your name:")
        room_num = st.selectbox("Select room number to book:", available_room_numbers)
        submitted = st.form_submit_button("Book Room")

    if submitted:
        if not customer_name:
            st.error("Please enter a name.")
            return

        # Find the selected room in the main list and book it
        found = False
        for room in st.session_state.rooms:
            if room.roomNumber == room_num and not room.isBooked:
                room.isBooked = True
                
                # Create new booking
                booking_id = st.session_state.next_booking_id
                new_booking = Booking(booking_id, customer_name, room_num)
                st.session_state.bookings.append(new_booking)
                
                # Increment booking ID counter
                st.session_state.next_booking_id += 1
                
                st.success(f"Room {room_num} successfully booked for {customer_name}. Booking ID: {booking_id}")
                found = True
                break
        
        if not found:
            st.error("Room not available or invalid room number.")

# Case 4: Display all bookings (used by cancel_booking)
def display_all_bookings():
    st.subheader("All Bookings")
    
    if not st.session_state.bookings:
        st.info("No bookings found.")
        return []

    data = {
        "Booking ID": [b.bookingID for b in st.session_state.bookings],
        "Customer Name": [b.customerName for b in st.session_state.bookings],
        "Room Number": [b.roomNumber for b in st.session_state.bookings],
    }
    st.dataframe(data, use_container_width=True)
    return st.session_state.bookings

# Case 3: Cancel booking
def cancel_booking():
    st.subheader("Cancel Booking")
    
    # Show current bookings so user knows which ID to cancel
    current_bookings = display_all_bookings()
    
    if not current_bookings:
        return # Stop if no bookings exist

    # Get a list of booking IDs for the dropdown
    booking_ids = [b.bookingID for b in current_bookings]

    with st.form("cancel_form"):
        booking_id_to_cancel = st.selectbox("Select Booking ID to cancel:", booking_ids)
        submitted = st.form_submit_button("Cancel Booking")

    if submitted:
        booking_to_remove = None
        for booking in st.session_state.bookings:
            if booking.bookingID == booking_id_to_cancel:
                booking_to_remove = booking
                break
        
        if booking_to_remove:
            # Find the corresponding room and mark it as available
            for room in st.session_state.rooms:
                if room.roomNumber == booking_to_remove.roomNumber:
                    room.isBooked = False
                    break
            
            # Remove the booking (much easier than in C)
            st.session_state.bookings.remove(booking_to_remove)
            
            st.success(f"Booking ID {booking_id_to_cancel} has been canceled successfully.")
            # st.rerun() is implicitly called when form is submitted, updating the list
        else:
            st.error("Invalid booking ID.")

# --- Main app logic (replaces C's main()) ---

st.title("🛎️ Hotel Management System")

# Ensure state is initialized
initialize_state()

# Use a sidebar for navigation (replaces the text menu)
menu = [
    "Display Available Rooms",
    "Book a Room",
    "Cancel Booking",
    "Display All Bookings"
]
choice = st.sidebar.radio("Menu", menu)

# Call the appropriate function based on the choice
if choice == "Display Available Rooms":
    display_available_rooms()
elif choice == "Book a Room":
    book_room()
elif choice == "Cancel Booking":
    cancel_booking()
elif choice == "Display All Bookings":
    display_all_bookings()