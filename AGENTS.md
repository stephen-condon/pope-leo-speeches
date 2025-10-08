---
globs:
  - '**/*.py'
---

Do not install new dependencies without confirming & justifying your choice.

---
# Architecture

- program flow
    - query #operations to pull writings & speeches from vatican.va
    - assemble #operations to collate writings & speeches into a common data structure
    - display #operations involving printing individual writings & speeches out in the terminal based on user input
- folder structure
    - src #operations to implement the program flow
    - cli #define cli interface including flags

---
# Requirements
- Create a CLI-based tool to pull all writings & speeches by Pope Leo from the vatican.va website, collate data into a common data structure, and render most recent items to the terminal
- the user should be able to pass in a date in MM-DD-YYYY format, to only see items from that date
    - if the user passes a date, only retrieve writings & speeches for that date
- the user should be able to define a limit to restrict how many items are returned, this will default to 5
- the user should be able to define a category of speeches to restrict respond to, this category should corrspond to the categories on the vatican.va website
- the code produced should feature >90% unit test coverage, and these tests must pass for a successful result
    - unit tests should mock all external dependencies
    - after intial implementation, please confirm all changes
- the code produced should be tested with a couple end-to-end tests to verify functionality
    - run without any flags
    - run restricted to a date
    - run restricted to a category
    - run restricted to a single result
- test all solutions by running a limit=1 call for all categories, 1 document should be returned for each call