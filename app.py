from source.main import main

# python version >= 3.10
# entry point of the application. runs with the following commands from root dir:

# python app.py                     calculates using the input provided in the task
# python app.py -f input2.txt       calculates with extended task's input

# pytest needs to be installed for running tests:
# pip install -r requirements.txt
# pytest

if __name__ == "__main__":
    main()
