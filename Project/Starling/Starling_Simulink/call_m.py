import matlab.engine

def run_matlab_script_from_path(script_name, script_directory):
    # Start MATLAB engine
    eng = matlab.engine.start_matlab()

    # Add the directory containing the .m file to MATLAB's path
    eng.addpath(script_directory)

    # Run the .m file
    eng.eval("{}".format(script_name), nargout=0)

    # Optionally, remove the path if you no longer need it
    eng.rmpath(script_directory)

    # Stop the MATLAB engine
    eng.quit()

script= "starling_launcher"
dir = "E:\Pycharm\myenv\Thesis\Starling\Starling_Simulink"
run_matlab_script_from_path(script,dir)
