from backend.services import CampusStageService

# Import tkinter for front end
import tkinter as tk
from tkinter import messagebox


service = None
root = None

# Start of LLM Code
# We had an error with tkinter not generating a new window
# We asked ChatGPT why this was happening and it suggested creating a function to clear the window
# https://chatgpt.com/c/682a5f39-29ec-8003-9c56-991decad2b2b
def clear_window():
    # Destroy each widget
    for widget in root.winfo_children():
        widget.destroy()
# End of LLM Code

# Start screen function
def startScreen():
    # Clear the current window in tkinter
    clear_window()

    # Welcome message
    tk.Label(root, text = "Welcome to CampusStage!").pack()

    # Print buttons for user to either login or create an account
    tk.Button(root, text = "Login", command = get_account_type).pack()
    tk.Button(root, text = "Create Account", command = create_account).pack()



# Get the account type from the user
def get_account_type():
    # Clear window
    clear_window()

    # Ask User if they are an attendee or an organizer
    tk.Label(root, text = "Select Account Type:").pack()

    # Start of LLM Code
    # https://chatgpt.com/c/682a5fe1-9148-8003-a4b4-ca6f3a1df378
    # Originally when clicking the buttons, it was not directing to the correct page so we asked ChatGPT why this was happening
    # Original code: tk.Button(root, text = "Attendee", command = login("Attendee")).pack()
    # Original code: tk.Button(root, text = "Organizer", command = login("Organizer")).pack()
    # ChatGPT suggested adding lambda to defer execution until the button is clicked
    # Create attendee button
    # if clicked, will navigate to attendee login
    tk.Button(root, text = "Attendee", command = lambda: login("Attendee")).pack()

    # Create Organizer Button
    # If clicked, will navigate to organizer login
    tk.Button(root, text = "Organizer", command = lambda: login("Organizer")).pack()

    # End of LLM Code

# Login function
# Takes account type as a parameter
def login(account_type):
    # Clear the window
    clear_window()

    # Login page label
    tk.Label(root, text = f"{account_type} Login", font = ("", 16, "bold")).pack(pady=10)

    # Get username text entry
    tk.Label(root, text = "username").pack()
    username_entry = tk.Entry(root)
    username_entry.pack()

    # Get password text entry
    tk.Label(root, text = "Password").pack()
    password_entry = tk.Entry(root, show = '*')
    password_entry.pack()

    # Function to handle login operations
    def login_operations():
        # Get username and password
        username = username_entry.get()
        password = password_entry.get()

        try:
            result = service.login(account_type, username, password)
        except Exception as error:
            messagebox.showerror("Error", f"Login failed: {error}")
            return

        if not result:
            messagebox.showerror("Error", "Invalid username or password.")
            return

        # If login is successful (the username/password combination exists in the database)
        # Then allow user into application
        if result:
            messagebox.showinfo("Success", "Login Successful!")

            # If the user is an attendee, direct them to the attendee dashboard
            if account_type == "Attendee":
                # Call the attendee operations function with the current ID
                attendee_operations(result)
            else:
                # Call the organizer operations function with the current ID
                organizer_operations(result)

    # Login button
    # Calls login operations function
    tk.Button(root, text="Login", command=login_operations).pack(pady=10)

# Attendee operations
# Takes in parameter of Attendee ID
def attendee_operations(attendee_id):
    # Clear window
    clear_window()

    # Attendee dashboard
    tk.Label(root, text="Attendee Dashboard", font=("", 16, "bold")).pack(pady=10)

    # Options Menu
    tk.Button(root, text="Events", command =lambda: view_events(attendee_id)).pack()
    tk.Button(root, text="Performers", command =lambda: view_performers(attendee_id)).pack()
    tk.Button(root, text="Venues", command =lambda: view_venues(attendee_id)).pack()
    tk.Button(root, text="Reserve Ticket", command =lambda: reserve_ticket(attendee_id)).pack()
    tk.Button(root, text="My Tickets", command =lambda: my_tickets(attendee_id)).pack()
    tk.Button(root, text="Cancel a Ticket", command =lambda: cancel_ticket(attendee_id)).pack()
    tk.Button(root, text="View Events by Performer", command =lambda: events_by_performer(attendee_id)).pack()
    tk.Button(root, text="View Events by Venue", command =lambda: events_by_venue(attendee_id)).pack()
    tk.Button(root, text="Popular Performers", command=lambda: popular_performers(attendee_id)).pack()
    tk.Button(root, text="Export My Tickets (CSV)", command=lambda: export_my_tickets_to_csv(attendee_id)).pack()


    # Logout Button
    # Returns to start screen
    tk.Button(root, text="Logout", command = startScreen).pack(pady=20)


# Organizer operations
# Takes in parameter or Organizer ID
def organizer_operations(organizer_ID):
    # Clear window
    clear_window()

    # Organizer dahsboard
    tk.Label(root, text="Organizer Dashboard", font=("", 16, "bold")).pack(pady=10)

    # Options menu
    tk.Button(root, text="Update Event Info", command =lambda: update_event(organizer_ID)).pack()
    tk.Button(root, text="Update Performer Info", command =lambda: update_performer(organizer_ID)).pack()
    tk.Button(root, text="Update Venue Info", command =lambda: update_venue(organizer_ID)).pack()
    tk.Button(root, text="Cancel Event", command =lambda: cancel_event(organizer_ID)).pack()
    tk.Button(root, text="Event Count by Venue", command=lambda: event_count_by_venue(organizer_ID)).pack()
    tk.Button(root, text="Export Events (CSV)", command=lambda: export_events_to_csv()).pack()

    # Logout Button
    # Returns to start screen
    tk.Button(root, text="Logout", command = startScreen).pack(pady=20)


# Create a new account
def create_account():
    # Clear the window
    clear_window()

    # Create Account label
    tk.Label(root, text="Create Account", font = ("", 16, "bold")).pack(pady=10)

    # Select account type Label
    tk.Label(root, text="Select Account Type:").pack()

    # Create variable for account type
    # I referenced this website to read more about tk.StringVar()
    # https://stackoverflow.com/questions/69738637/tkinter-stringvar
    account_type = tk.StringVar()

    # Create Organizer and Attendee buttons and store selection as account_type
    tk.Radiobutton(root, text="Attendee", variable=account_type, value="Attendee").pack()
    tk.Radiobutton(root, text="Organizer", variable=account_type, value="Organizer").pack()

    # Get username
    tk.Label(root, text="Username").pack()
    # Get username entry
    username_entry = tk.Entry(root)
    username_entry.pack()

    # Get password
    tk.Label(root, text="Password").pack()
    # Get password entry
    # Show * instead of letters when typing
    password_entry = tk.Entry(root, show="*")
    password_entry.pack()

    # Get name
    tk.Label(root, text="Name").pack()
    # Get name entry
    name_entry = tk.Entry(root)
    name_entry.pack()

    # Get email
    tk.Label(root, text="Email").pack()
    # Get email entry
    email_entry = tk.Entry(root)
    email_entry.pack()


    # Function to enter the new user into the database
    def register_user():
        # Add changes to SQL
        # Get all values
        account = account_type.get()
        username = username_entry.get()
        password = password_entry.get()
        name = name_entry.get()
        email = email_entry.get()

        # Make sure all feilds have a value:
        # If a value is missing, show an error message and return
        if not (account and username and password and name and email):
            messagebox.showerror("Error", "Please enter a value for all items.")
            return

        try:
            service.register(account, username, password, name, email)
        except ValueError as error:
            messagebox.showerror("Error", str(error))
            return
        except Exception as error:
            messagebox.showerror("Error", f"Could not create account: {error}")
            return
        messagebox.showinfo("Success", f"Created new {account} account!")
        startScreen()

    # Button to create an account
    # Calls register_user function to submit the changes to the database
    tk.Button(root, text="Create Account", command=register_user).pack(pady=10)


# View Events
def view_events(attendee_id):
    # clear window
    clear_window()
    # Page label
    tk.Label(root, text="View Events", font = ("", 16, "bold")).pack(pady=10)

    # Query to get all scheduled events
    # Select from vEventInfo view
    # Order by date and time
    results = service.list_events()

    # If none, return an error message
    if not results:
        messagebox.showerror("Error", 'No events found')
        return

    # Loop through results and display each event
    for event in results:
        name, date, time, venue, location, price = event
        # Return each individual event with its corresponding info
        tk.Label(root, text = f"{name} | {date} {time} | {venue} ({location}) | ${price:.2f}").pack()

    # Logout button
    tk.Button(root, text="Back", command=lambda: attendee_operations(attendee_id)).pack(pady=20)

# View Performers
def view_performers(attendee_id):
    # Clear window
    clear_window()
    # Page label
    tk.Label(root, text="Performers", font = ("", 16, "bold")).pack(pady=10)

    # Query to get all performers ordered by name
    # Select from vPerformerInfo view
    results = service.list_performers()

    # If no performers, return error message
    if not results:
        messagebox.showerror("Error", 'No performers found')
        return

    # Loop through and display each performer's name and genre
    for name, genre in results:
        tk.Label(root, text = f"{name} | {genre or 'N/A'}").pack()

    # Back button
    tk.Button(root, text="Back", command=lambda: attendee_operations(attendee_id)).pack(pady=20)


# View Venues
def view_venues(attendee_id):
    # Clear window
    clear_window()
    # Page label
    tk.Label(root, text="Venues", font = ("", 16, "bold")).pack(pady=10)

    # Query to get venue info ordered by name
    # Select from vVenueInfo view
    results = service.list_venues()

    # If no venues, return error message
    if not results:
        messagebox.showerror("Error", "No venues found")
        return

    # Display each venue name, location, and capacity
    for name, location, capacity in results:
        tk.Label(root, text = f"{name} | {location or 'N/A'} | Capacity: {capacity}").pack()

    # Back button
    tk.Button(root, text="Back", command=lambda: attendee_operations(attendee_id)).pack(pady=20)


# Reserve a ticket
def reserve_ticket(attendee_id):
    # Clear window
    clear_window()
    # Page label
    tk.Label(root, text="Reserve Ticket", font=("", 16, "bold")).pack(pady=10)

    # Scheduled events that still have seats, sorted by date
    results = service.list_available_events()

    # If no events, return error
    if not results:
        messagebox.showerror("Error", "No events available")
        return

    # Dropdown to select event
    # Price comes from the event itself, so the attendee doesn't enter it
    event_var = tk.StringVar(root)
    event_options = [
        f"{name} at {venue} on {date} | ${price:.2f} | {seats} left (ID: {event_id})"
        for event_id, name, date, venue, price, seats in results
    ]
    event_var.set(event_options[0])
    tk.Label(root, text="Select Event:").pack()
    tk.OptionMenu(root, event_var, *event_options).pack()

    # Function to add a ticket to the database
    def submit_ticket():
        selected = event_var.get()
        event_id = int(selected.split("ID: ")[1].replace(")", ""))
        try:
            # Transaction that checks status and seats before inserting
            service.reserve_ticket(event_id, attendee_id[0])
            messagebox.showinfo("Success", "Ticket reserved successfully!")
            attendee_operations(attendee_id)
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to reserve ticket: {str(e)}")

    tk.Button(root, text="Confirm Reservation", command=submit_ticket).pack(pady=10)
    tk.Button(root, text="Back", command=lambda: attendee_operations(attendee_id)).pack(pady=10)


# View Tickets
def my_tickets(attendee_id):
    # Clear window
    clear_window()
    # Page label
    tk.Label(root, text="My Tickets", font = ("", 16, "bold")).pack(pady=10)

    # Query to get ticket info sorted by date
    results = service.list_my_tickets(attendee_id[0])

    # If no tickets found, return an error message
    if not results:
        messagebox.showinfo("Error", 'You have no tickets')
        return

    # Display each ticket with event, venue, price, and status
    for ticket_id, name, date, time, venue, price, status in results:
        tk.Label(root, text=f"#{ticket_id} | {name} | {date} {time} | {venue} | ${price:.2f} | {status}").pack()

    # Back button
    tk.Button(root, text="Back", command=lambda: attendee_operations(attendee_id)).pack(pady=20)


# Cancel one of the attendee's reserved tickets
def cancel_ticket(attendee_id):
    clear_window()
    tk.Label(root, text="Cancel a Ticket", font = ("", 16, "bold")).pack(pady=10)

    # Only reserved tickets can be cancelled
    results = [row for row in service.list_my_tickets(attendee_id[0]) if row[6] == "Reserved"]

    if not results:
        messagebox.showinfo("Info", "You have no reserved tickets.")
        attendee_operations(attendee_id)
        return

    ticket_var = tk.StringVar(root)
    ticket_options = [f"{name} on {date} (ID: {ticket_id})" for ticket_id, name, date, *_ in results]
    ticket_var.set(ticket_options[0])
    tk.Label(root, text="Select Ticket:").pack()
    tk.OptionMenu(root, ticket_var, *ticket_options).pack()

    def submit_cancel():
        selected = ticket_var.get()
        ticket_id = int(selected.split("ID: ")[1].replace(")", ""))
        if not messagebox.askyesno("Confirm", "Cancel this ticket?"):
            return
        try:
            service.cancel_ticket(ticket_id, attendee_id[0])
            messagebox.showinfo("Success", "Ticket cancelled.")
            attendee_operations(attendee_id)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    tk.Button(root, text="Cancel Ticket", command=submit_cancel).pack(pady=10)
    tk.Button(root, text="Back", command=lambda: attendee_operations(attendee_id)).pack(pady=10)


# Events by performer
def events_by_performer(attendee_id):
    # Clear window
    clear_window()
    # Page label
    tk.Label(root, text="View Events by Performer", font = ("", 16, "bold")).pack(pady=10)

    # Query to get performers ordered by name
    results = service.list_performer_choices()

    # If no performers, return error
    if not results:
        messagebox.showinfo("Error", "No performers available")
        return

    # Dropdown setup to select a performer
    performer_var = tk.StringVar(root)
    performer_options = [f"{name} (ID: {performerID})" for performerID, name in results]
    performer_var.set(performer_options[0])

    # Get performer selection
    tk.Label(root, text="Select Performer:").pack()
    tk.OptionMenu(root, performer_var, *performer_options).pack()

    # Display
    result_frame = tk.Frame(root)
    result_frame.pack(pady=10)

    # Function to fetch and display events
    def fetch_events():
        # Clear results from a previous search
        for widget in result_frame.winfo_children():
            widget.destroy()

        # get selected performer
        selected = performer_var.get()
        performer_id = int(selected.split("ID: ")[1].replace(")", ""))

        # Query to get events for given performer ordered by date
        event_results = service.events_by_performer(performer_id)

        # If no events, return an error
        if not event_results:
            messagebox.showerror("Error", 'No events found for this performer')
            return

        # Print out events
        for performer_name, event_name, date, venue in event_results:
            tk.Label(result_frame, text=f"{performer_name}: {event_name} | {date} | {venue}").pack()

    # Add view events button
    tk.Button(root, text="View Events", command=fetch_events).pack(pady=5)
    # Back button
    tk.Button(root, text="Back", command=lambda: attendee_operations(attendee_id)).pack(pady=10)



# Events by venue
def events_by_venue(attendee_id):
    # Clear window
    clear_window()
    # Page label
    tk.Label(root, text="View Events by Venue", font = ("", 16, "bold")).pack(pady=10)

    # Query to get venues ordered by name
    results = service.list_venue_choices()

    # If no venues, return an error
    if not results:
        messagebox.showerror("Error", "No venues available")
        return

    # Dropdown setup to select a venue
    venue_var = tk.StringVar(root)
    venue_options = [f"{name} (ID: {venueID})" for venueID, name in results]
    venue_var.set(venue_options[0])

    # Get venue selection
    tk.Label(root, text="Select Venue:").pack()
    tk.OptionMenu(root, venue_var, *venue_options).pack()

    # Display
    result_frame = tk.Frame(root)
    result_frame.pack(pady=10)

    # Function to fetch and display events
    def fetch_events():
        # Clear results from a previous search
        for widget in result_frame.winfo_children():
            widget.destroy()

        selected = venue_var.get()
        venue_id = int(selected.split("ID: ")[1].replace(")", ""))

        # Query to get events for given venue ordered by date
        event_results = service.events_by_venue(venue_id)

        # If no events, return an error
        if not event_results:
            messagebox.showerror("Error", 'No events found for this venue')
            return

        # Print out events
        for venue_name, event_name, date in event_results:
            tk.Label(result_frame, text=f"{venue_name}: {event_name} | {date}").pack()

    # Add view events button
    tk.Button(root, text="View Events", command=fetch_events).pack(pady=5)
    # Back button
    tk.Button(root, text="Back", command=lambda: attendee_operations(attendee_id)).pack(pady=10)


def update_event(organizer_id):
    # Clear window
    clear_window()
    # Page label
    tk.Label(root, text="Update Event Info", font = ("", 16, "bold")).pack(pady=10)

    # Only events this organizer manages
    results = service.list_managed_events(organizer_id[0])

    # If no events, return error
    if not results:
        messagebox.showerror("Error", "You don't manage any scheduled events")
        return

    # Create dropdown to select event to update
    tk.Label(root, text="Select Event to Update:").pack()
    event_var = tk.StringVar(root)
    event_options = [f"{name} on {date} (ID: {eventID})" for eventID, name, date in results]
    event_var.set(event_options[0])
    tk.OptionMenu(root, event_var, *event_options).pack()

    #  Get Event name entry
    tk.Label(root, text="New Event Name:").pack()
    name_entry = tk.Entry(root)
    name_entry.pack()

    # Get event date entry
    tk.Label(root, text="New Event Date (YYYY-MM-DD):").pack()
    date_entry = tk.Entry(root)
    date_entry.pack()

    # Get event time entry
    tk.Label(root, text="New Event Time (HH:MM):").pack()
    time_entry = tk.Entry(root)
    time_entry.pack()

    # Update function
    def submit_update():
        # Get selected event, name, date, and time
        selected = event_var.get()
        event_id = int(selected.split("ID: ")[1].replace(")", ""))
        new_name = name_entry.get().strip()
        new_date = date_entry.get().strip()
        new_time = time_entry.get().strip()

        # If anything is missing, show an error
        if not new_name or not new_date or not new_time:
            messagebox.showerror("Error", "Please enter a new name, date, and time.")
            return

        try:
            service.update_event(organizer_id[0], event_id, new_name, new_date, new_time)
            messagebox.showinfo("Success", "Event updated successfully.")
            organizer_operations(organizer_id)
        except Exception as e:
            messagebox.showerror("Error", f"Update failed: {str(e)}")

    tk.Button(root, text="Submit Update", command=submit_update).pack(pady=10)
    tk.Button(root, text="Back", command=lambda: organizer_operations(organizer_id)).pack(pady=10)


def update_performer(organizer_ID):
    # Clear window
    clear_window()
    # Page label
    tk.Label(root, text="Update Performer Info", font = ("", 16, "bold")).pack(pady=10)

    # Query to get performer info
    results = service.list_editable_performers()

    # If no performers, return error
    if not results:
        messagebox.showerror("Error", "No performers available")
        return

    # Dropdown to select performer to update
    tk.Label(root, text="Select Performer to Update:").pack()
    performer_var = tk.StringVar(root)
    performer_options = [f"{name} | {genre} (ID: {performerID})" for performerID, name, genre in results]
    performer_var.set(performer_options[0])
    tk.OptionMenu(root, performer_var, *performer_options).pack()

    # Input fields for new name and new genre
    tk.Label(root, text="New Performer Name:").pack()
    name_entry = tk.Entry(root)
    name_entry.pack()

    tk.Label(root, text="New Genre:").pack()
    genre_entry = tk.Entry(root)
    genre_entry.pack()

    def submit_update():
        selected = performer_var.get()
        performer_id = int(selected.split("ID: ")[1].replace(")", ""))
        new_name = name_entry.get().strip()
        new_genre = genre_entry.get().strip()

        # Makes sure that both fields are filled
        if not new_name or not new_genre:
            messagebox.showerror("Error", "Please enter both new name and genre.")
            return

        try:
            service.update_performer(new_name, new_genre, performer_id)
            messagebox.showinfo("Success", "Performer updated successfully.")
            organizer_operations(organizer_ID)
        except Exception as e:
            messagebox.showerror("Error", f"Update failed: {str(e)}")

    # Button to submit the update
    tk.Button(root, text="Submit Update", command=submit_update).pack(pady=10)
    # Button to return to organizer operations page
    tk.Button(root, text="Back", command=lambda: organizer_operations(organizer_ID)).pack(pady=10)



def update_venue(organizer_ID):
    # Clear window
    clear_window()
    # Page label
    tk.Label(root, text="Update Venue Info", font = ("", 16, "bold")).pack(pady=10)

    # Query to get venue info
    results = service.list_editable_venues()

    # If no venues, return error
    if not results:
        messagebox.showerror("Error", "No venues available")
        return

    # Create dropdown to select venue
    tk.Label(root, text="Select Venue to Update:").pack()
    venue_var = tk.StringVar(root)
    venue_options = [f"{name} (ID: {venueID})" for venueID, name in results]
    venue_var.set(venue_options[0])
    tk.OptionMenu(root, venue_var, *venue_options).pack()

    # Input fields for new location and capacity
    tk.Label(root, text="New Location:").pack()
    location_entry = tk.Entry(root)
    location_entry.pack()

    tk.Label(root, text="New Capacity:").pack()
    capacity_entry = tk.Entry(root)
    capacity_entry.pack()

    # Handles form submission and updates the venue
    def submit_update():
        selected = venue_var.get()
        venue_id = int(selected.split("ID: ")[1].replace(")", ""))
        location = location_entry.get().strip()

        # Validate capacity input
        try:
            capacity = int(capacity_entry.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Capacity must be an integer.")
            return

        if not location:
            messagebox.showerror("Error", "Please fill out all fields.")
            return

        try:
            service.update_venue(location, capacity, venue_id)
            messagebox.showinfo("Success", "Venue updated successfully.")
            organizer_operations(organizer_ID) # Return to organizer menu
        except Exception as e:
            messagebox.showerror("Error", f"Update failed: {str(e)}")

    # Button to submit the update
    tk.Button(root, text="Submit Update", command=submit_update).pack(pady=10)
    # Button to go back to organizer operations page
    tk.Button(root, text="Back", command=lambda: organizer_operations(organizer_ID)).pack(pady=10)



# Transaction
# Cancel Event
# Sets the event's status to 'Cancelled' and cancels all of its reserved tickets
# Rows stay in the database rather than being deleted
def cancel_event(organizer_ID):
    # clear window
    clear_window()
    # Page label
    tk.Label(root, text="Cancel Event", font = ("", 16, "bold")).pack(pady=10)

    # Only events this organizer manages
    results = service.list_managed_events(organizer_ID[0])

    if not results:
        messagebox.showerror("Error", "You don't manage any scheduled events")
        return

    tk.Label(root, text="Select Event to Cancel:").pack()
    event_var = tk.StringVar(root)
    event_options = [f"{name} on {date} (ID: {eventID})" for eventID, name, date in results]
    event_var.set(event_options[0])
    tk.OptionMenu(root, event_var, *event_options).pack()

    # Function to confirm event cancellation
    def confirm_cancel():
        selected = event_var.get()
        event_id = int(selected.split("ID: ")[1].replace(")", ""))
        event_name = selected.split(" on ")[0]

        if not messagebox.askyesno("Confirm Cancel", f"Are you sure you want to cancel {event_name}?\nAll reserved tickets will be cancelled."):
            messagebox.showinfo("Cancelled", "Event was not cancelled.")
            return
        try:
            service.cancel_event(organizer_ID[0], event_id)
            messagebox.showinfo("Success", f"{event_name} cancelled.")
            organizer_operations(organizer_ID)
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {e}")

    # Cancel event button
    tk.Button(root, text="Cancel Event", command=confirm_cancel).pack(pady=10)

    # Back button
    tk.Button(root, text="Back", command=lambda: organizer_operations(organizer_ID)).pack(pady=20)




# Aggregation/group by
# Event count by venue
# Counts the number of scheduled events at each venue and orders by venue with most events first
def event_count_by_venue(organizer_ID):
    clear_window()
    tk.Label(root, text="Event Count by Venue", font=("", 16, "bold")).pack(pady=10)

    # GROUP BY QUERY
    results = service.event_count_by_venue()

    if not results:
        messagebox.showinfo("Info", "No event data available.")
        return

    # Results
    for venue_name, num_events in results:
        tk.Label(root, text=f"{venue_name}: {num_events} event(s)").pack()

    tk.Button(root, text="Back", command=lambda: organizer_operations(organizer_ID)).pack(pady=20)


# Feature with subquery
# Performers featured at two or more scheduled events
def popular_performers(attendee_id):
    clear_window()
    tk.Label(root, text="Popular Performers (2+ Events)", font=("", 16, "bold")).pack(pady=10)

    # Query with subquery
    results = service.popular_performers()

    # If no result, show error
    if not results:
        messagebox.showerror("Error", "No performers found with 2+ events.")
        return

    # Display performer name and genre
    for name, genre in results:
        tk.Label(root, text=f"{name} | {genre or 'N/A'}").pack()

    # Back button
    tk.Button(root, text="Back", command=lambda: attendee_operations(attendee_id)).pack(pady=20)


def export_events_to_csv():
    file_path = service.export_events()
    if file_path is None:
        messagebox.showerror("Error", "No events to export.")
        return
    messagebox.showinfo("Success", f"Events exported to '{file_path.name}'.\n\nFile Path: {file_path}")


def export_my_tickets_to_csv(attendee_id):
    file_path = service.export_tickets(attendee_id[0])
    if file_path is None:
        messagebox.showerror("Error", "You have no tickets to export.")
        return
    messagebox.showinfo("Success", f"Tickets exported to '{file_path.name}'.\n\nFile Path: {file_path}")


def main():
    global root, service
    service = CampusStageService()
    try:
        root = tk.Tk()
        root.title("CampusStage")
        startScreen()
        root.mainloop()
    finally:
        service.close()


if __name__ == "__main__":
    main()
