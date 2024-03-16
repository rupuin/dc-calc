from source.main import main

# python version >= 3.10
# entry point of the application. runs with the following commands:

# python app.py                     calculates using the input provided in the task
# python app.py -f input2.txt       calculates with extended task's input

# pytest needs to be installed to run tests:
# pip install -r requirements.txt   installs pytest and pytest-cov
# pytest                            runs the tests
# pytest --cov                      displays in percent how much code is covered with tests

if __name__ == "__main__":
    main()
