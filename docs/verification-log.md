Requested: ChatGPT Work, intro to spiral process

Generated: 3 problems, the worst risk, 1 hypothetical experiment

Claimed: product will fail due to a lack of tutors or students

Verified: Nothing, no code to run, experiment hypothetical only

Not verified: Nothing, no code to run, experiment hypothetical only

##

Requested: CHatGPT Luna 6, to generate a Mermaid Diagram about our issue on Tutor_based_Matching

Generated: an image of diagram

Claimed: to keep track of all the thing our system keeps track of

Verified: Does keep track of some of our things

Not Verified: what input goes to where
##
Requested: CHatGPT Luna 6, to create a Mermaid Diagram based on our main code file for now

Generated: an image of a diagram
<img width="1154" height="1512" alt="mermaid-diagram" src="https://github.com/user-attachments/assets/51d45553-f6b6-4a72-8546-fb6cbe0f88d0" />

Claimed: keeps track of what each class fields and methods. showing if one class keep another 

Verified: Some of the classes are kept.

Not Verified: If these are the only classes that we'll truly need.

##
Requested: CHatGPT Luna 6, to create a table to see how many files/projects every code imports and to rank them

Generated: a table:
<img width="593" height="233" alt="image" src="https://github.com/user-attachments/assets/c0ba6946-6652-4293-975b-ec244728f643" />

Claimed: The two test files tie for second place; neither is imported by another project file. 
Filenames weren’t included, so it identified them by their pasted code.

Verified: the application file imports no project files, and that each pasted test file imports app with import app as app_module

##
Requested: ChatGPT 6 Luna, check our most important file, and to describe it's symptoms as well as a potential fix

Generated:  a symptom in a paragraph, and a solution in a paragraph 

Claimed: Symptom: find_tutors() in app.py handles the Flask request, validates the subject, filters the sample tutor list, and builds the JSON response in one function. A solution it proposed is that we could create a different file to handle all the filtering of the tutors so that if more filters were to get added later on we  without needing to change the main file.

Verified: That adding another file would be better in order to better implement changes if needed later on to the filtering. 

Not Verified: How long the file would be 

Not Verified: the actual filenames, whether the two identical test excerpts are separate files, 
or whether there are other project files or imports beyond what you pasted


##
Requested: ChatGPT Luna 6, with our requirements to generate a file that would handle only the tutor-matching function. And to write a test for it. 

Generated: 2 new files, 1 edited file

Claimed: that the tutor_matching.py will handle all of the tutor to student matching functionality of our project. 

Verified: the matcher requires the subject, weekday (day), and time all to match. It ignores capitalization and trims surrounding spaces. The Flask route returns JSON errors for missing inputs and a no-results message when there are no matches.

Not verified: the search is connected to your project’s database or main UI, that it can return 20–30 tutors quickly, or that it handles a tutor-list 503 failure. The sample list is in memory and contains only Ana and Ben. Also, the route uses day values such as Monday; it doesn’t match calendar dates. So quality would still be an issue.


##
Requested: ChatGPT 5.6 Sol, to help fix the inability of the tutor_test file to pass the test requirement

Generated: 1 edited file, ci.yml

Claimed: The tutor_test file will now pass and work as intended, with functionality that proves our current app design is running, without ruining the testing of other files

Verified: The tutor_test file passes and works as intended, with functionality that proves our current app design runs as intended

Not Verified: the updated ci.yml file may not work as intended for any new files we add. Due to the nature of the request, it was updated to ensure the tutor_test file could be run

##

Requested: ChatGPT 6 Luna, to make HTML code that will house the front page of our project and that's it's able to read our our already existing python code, to show a place to type a subject, day, and time. 

Generated: 1 HTML file, and 2 edited files

Claimed to be able to read our python code and return json responses depending on the inputs.

Verified: The home-page route / returns HTTP 200 and includes the tutor search form’s subject, day, and time fields.
A search for Mathematics on Monday at 4:00 PM returns Ana in the expected JSON format.
An empty subject returns HTTP 400 with the JSON error "Enter a subject".
A search with no matching tutor returns a JSON message and an empty tutor list.

Not Verified: That a browser runs the form’s JavaScript and displays search results correctly. The home-page test checks the HTML fields, but it doesn’t submit the form in a browser.
That missing day and missing time return the right errors. The app has checks for them, but the current tests don’t cover those cases.
That matching works for every subject, day, and time combination; the tests use only a few examples and the sample tutor list.
Profiles, reviews, login, real tutor data, or other future features. They aren’t implemented in these files.

##

Requested: Copilot: To make the main app be able to read the rest of the added functions and be able to reflect that on the website, and too change the website menu system to a drop down menu.

Generated: 3 file changes

Claimed: Added all the features into the main app.py file and our index.html file, and stores the profile information, as well as allows tutors to create sessions that will pop up if a user tries to search for it. 

Verified: The profiles are stored within the database of the website and shows the sessions made by tutors that have a profile made. Sessions made by non-tutors aren't allowed. Student profiles can also be created and be stored, and also that guardian profiles are created and stored. 

Not Verified: Whether an ID or username belongs to the person entering it, or whether the person is actually a student, guardian, or tutor.
A student ID’s length or format—only that it’s nonblank and unused.
That submitted subjects are from the dropdown, or that a tutor actually teaches that subject.
That a session date is in the future or within a particular year. The day field on the session form is not used; the app derives the day from the date.
That profile availability is a valid time on the server; the browser’s time input provides the main constraint.

##
##
Requested: ChatGPT Luna to help me understand the datetime function to create input validation functions regarding time and date and the way it should be accepted from the user and the way I wanted it to be displayed, along with validation for usernames for users.

Generated: loops for date and time functions and for the name validation 

Claimed: time and date are going to be accepted correctly and the loops will reject and invalid input while instructing the user how to do it the accepted way 

Verified: I checked that the input validation loops reject invalid entries and accept valid ones, and that the date and time functions return and print the expected values for the inputs I tried.

Not verified: I did not test every possible input or edge case, so I can’t confirm that the functions handle all situations correctly.

