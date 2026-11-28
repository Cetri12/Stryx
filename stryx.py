#Opal1 Module Parser. Modified 11/10/2026 for Stryx/Opal++ use. 
#Origianlly an ESPython 1.07.05 parser modified by opal1
import sys
import subprocess
from pathlib import Path
import os

LINES = [] #The individual lines
POS = 0 #Position in the line
READ = True #Tells the parser if it should read the code. off for comments and strings
DEPTH = 0 #Depth in the parenthesis
LCHAR = [] #line split into it's chars
STRIN = False #If the parser is in a string
GRID = [] #The list of each edited line. is re-inserted back into the file at the end.
COMMENT = False #Tracker to check if the parer is in a comment
runtime = "python" #The runtime of final executable
LIBS = [] #The python libraries used in the code
EQONLIN = False #If there is an operator such as =, ==, or != on that line
output = "" #the final code to be executed by the stryx module
FSYN = False #The specific syntax found on line, as turing stryx into C++ is a complex process...
MLC = False #Multi-Line comment
LNUM = 0 #Line Number
PRN = False #Used by println(); to mark a ) for conversion to << "/n"

Version = "Version 1.2"
Build_Data = [Version, "Stryx/Opal++ Modular Parser", "Gen1"]

def tutorial():
    print("\n\n")
    tutorial_path = Path(__file__).parent / "tutorial.txt"
    with open (tutorial_path, "r", encoding="utf-8") as ttrf:
        tttxt = ttrf.read()
    print(tttxt)

def commands():
    print("Commands:")
    print("stryx.run(<file path>)")
    print("stryx.tutorial()")

def run(stryx):
    global READ
    global DEPTH
    global POS
    global LCHAR
    global STRIN
    global GRID
    global COMMENT
    global LIBS
    global EQONLIN
    global output
    global FSYN
    global MLC
    global LNUM
    global PRN


    LNUM = 0
    
    with open(stryx, "r") as file:
        lines = file.readlines()

    if not lines:
        print()
        print("Stryx Error: File is empty")
        print("\033[31m~~~~~~~~~~~~~~~~~~~~~~~~~~\033[0m")
        print()
        return "fail"

    for line in lines:
        LCHAR = list(line)
        POS = 0
        READ = True
        STRIN = False
        COMMENT = False
        EQONLIN = False
        ins = ""

        LNUM += 1 #Moves with the line properly :D


        #provides a copy of the line split by whitespace
        linestring = line.strip().split(" ")
    

        while POS < len(LCHAR):
            if not COMMENT and not MLC:
                
                if LCHAR[POS] == '"' or LCHAR[POS] == "'":
                    READ = not READ #Flips reading state
                    STRIN = not STRIN #Flips string mode

                if LCHAR[POS] == '\\' and LCHAR[POS+1] == '"':
                    READ = not READ
                    STRIN = not STRIN


                if "".join(LCHAR[POS:POS+2]) == "/*":
                    READ = False
                    MLC = True
                    COMMENT = True

            #End of a multi-line comment 
            if MLC:
                if "".join(LCHAR[POS:POS+2]) == "*/":
                    READ = True
                    MLC = False
                    COMMENT = False

            if READ:
                if LCHAR[POS] == "//":
                    READ = False
                    COMMENT = True


            #====================
            #Main syntax loop 
            #=====================
            if READ and not STRIN and not COMMENT and not MLC:

                # $$ Comments
                if "".join(LCHAR[POS:POS+2]) == "$$":
                    del LCHAR[POS:POS+2]
                    LCHAR.insert(POS, "//")
                    READ = False #Turns off for the comment :D
                    COMMENT = True


                #=====================
                #Includes statements
                #=====================

                #inlcude library
                if "".join(LCHAR[0:9]) == "#include ":
                    lib = linestring[1]
                    if "<" in lib or ">" in lib:
                        del LCHAR[0:9+1+len(lib)]
                        LCHAR.insert(0, f"#include {lib}")
                    else:
                        del LCHAR[0:9+1+len(lib)]
                        LCHAR.inesrt(0, f"#include <{lib}>")

                elif "".join(LCHAR[0:8]) == "include ":
                    lib = linestring[1]
                    if "<" in lib or ">" in lib:
                        del LCHAR[0:7+1+len(lib)]
                        LCHAR.insert(0, f"#include {lib}")
                    else:
                        del LCHAR[0:7+1+len(lib)]
                        LCHAR.insert(0, f"#include <{lib}>")
                    
                #import library
                if "".join(LCHAR[0:7]) == "import ":
                    lib = linestring[1]
                    if "<" in lib or ">" in lib:
                        del LCHAR[0:6+1+len(lib)]
                        LCHAR.insert(0, f"#include {lib}")
                    else:
                        del LCHAR[0:6+1+len(lib)]
                        LCHAR.insert(0, f"#include <{lib}>")

                #======================
                #print() to C++ ;-;
                #======================

                #print( -- > std::cout <<
                if "".join(LCHAR[POS:POS+6]) == "print(":
                    del LCHAR[POS:POS+6]
                    LCHAR.insert(POS, "std::cout << ")
                    FSYN = True

                #Replacing comma with C++ syntax
                if "".join(LCHAR[POS:POS+2]) == ", ":
                    del LCHAR[POS:POS+2]
                    LCHAR.insert(POS, ' << " " << ')

                    
                #======================
                #input() to C++
                #======================

                if "".join(LCHAR[POS:POS+6]) == "input(":
                    del LCHAR[POS:POS+6]
                    LCHAR.insert(POS, "std::getline(std::cin, ")
                

                #defining a string
                if "".join(LCHAR[POS:POS+13]) == "var string = ":
                    del LCHAR[POS:POS+13]
                    LCHAR.insert(POS, "std::string ")
                    
                #ending the code via returning 0
                if "".join(LCHAR[POS:POS+6]) == "finish":
                    del LCHAR[POS:POS+6]
                    LCHAR.insert(POS, "return 0")
                    
                #removing int from main class
                if "".join(LCHAR[POS:POS+6]) == "main()" and not "".join(LCHAR[POS-4:POS+6]) == "int main()":
                    del LCHAR[POS:POS+6]
                    LCHAR.insert(POS, "int main()")

                #=====================
                #Opening files in C++
                #=====================

                #open as: writing into a file
                if "".join(LCHAR[POS:POS+7]) == "open as":
                    del LCHAR[POS:POS+7]
                    LCHAR.insert(POS, "std::ofstream")
                    FSYN = False
                    

                #read as: reading a file
                if "".join(LCHAR[POS:POS+7]) == "read as":
                    del LCHAR[POS:POS+7]
                    LCHAR.insert(POS, "std::ifstream")
                    
                # .writef()
                if "".join(LCHAR[POS:POS+8]) == ".writef(":
                    del LCHAR[POS:POS+8] 
                    LCHAR.insert(POS, " << ")
                    FSYN = True                 

                #Getting rid of ) from print(), input(), or .writef()
                if "".join(LCHAR[POS:POS+1]) == ")" and FSYN == True:
                    del LCHAR[POS:POS+1]
                    FSYN = False

                #using strings normally
                if "".join(LCHAR[POS:POS+8]) == " string ":
                    del LCHAR[POS:POS+8]
                    LCHAR.insert(POS, " std::string ")

                #using strings normally
                if "".join(LCHAR[POS:POS+8]) == "(string ":
                    del LCHAR[POS:POS+8]
                    LCHAR.insert(POS, "(std::string ")

                #do int{
                if "".join(LCHAR[POS:POS+2]) == "do":
                    del LCHAR[POS:POS+2]
                    ins = linestring[1]
                    if "{" in ins:
                        ins.replace("{", "")
                        LCHAR.insert(POS, f"for (int i = 0; i < {ins}; i++) {{")
                    else:
                        LCHAR.insert(POS, f"for (int i = 0; i < {ins}; i++)")

                #Removing ins
                if "".join(LCHAR[POS:POS+len(ins)]) == ins and ins:
                    del LCHAR[POS:POS+len(ins)]

                #forever loop
                if "".join(LCHAR[POS:POS+7]) == "forever":
                    del LCHAR[POS:POS+7]
                    LCHAR.insert(POS, "while(True)")

                #lists
                if "".join(LCHAR[POS:POS+9]) == "list<int>":
                    del LCHAR[POS:POS+9]
                    LCHAR.insert(POS, "std::vector<int>")

                #str(), converts an int to a string
                if "".join(LCHAR[POS:POS+4]) == "str(":
                    del LCHAR[POS:POS+4]
                    LCHAR.insert(POS, "std::to_string(")

                #int(), converts a string to an int
                if "".join(LCHAR[POS:POS+4]) == "int(":
                    del LCHAR[POS:POS+4]
                    LCHAR.insert(POS, "std::stoi(")

                #exit(), stops program
                if "".join(LCHAR[POS:POS+6]) == " exit(":
                    del LCHAR[POS:POS+6]
                    LCHAR.insert(POS, " std::exit(")

                #.len() --> .size()
                if "".join(LCHAR[POS:POS+5]) == ".len(":
                    del LCHAR[POS:POS+5]
                    LCHAR.insert(POS, ".size(")

                #float(), converts a string to a float
                if "".join(LCHAR[POS:POS+6]) == "float(":
                    del LCHAR[POS:POS+6]
                    LCHAR.insert(POS, "std::stof(")

                #double(), converts a string to a double
                if "".join(LCHAR[POS:POS+7]) == "double(":
                    del LCHAR[POS:POS+7]
                    LCHAR.insert(POS, "std::stod(")

                #sleep()
                if "".join(LCHAR[POS:POS+6]) == "sleep(":
                    del LCHAR[POS:POS+6]
                    LCHAR.insert(POS, "std::this_thread::sleep_for(") #😭

                #ms() for sleep(ms())
                if "".join(LCHAR[POS:POS+3]) == "ms(":
                    del LCHAR[POS:POS+3]
                    LCHAR.insert(POS, "std::chrono::milliseconds(")

                #sec() for sleep(sec())
                if "".join(LCHAR[POS:POS+4]) == "sec(":
                    del LCHAR[POS:POS+4]
                    LCHAR.insert(POS, "std::chrono::seconds(")

                #and
                if "".join(LCHAR[POS:POS+3]) == "and":
                    del LCHAR[POS:POS+3]
                    LCHAR.insert(POS, "&&")

                #or
                if "".join(LCHAR[POS:POS+2]) == "or":
                    del LCHAR[POS:POS+2]
                    LCHAR.insert(POS, "||")

                #not
                if "".join(LCHAR[POS:POS+3]) == "not":
                    del LCHAR[POS:POS+3]
                    LCHAR.insert(POS, "!")

                #let/var --> auto
                if "".join(LCHAR[POS:POS+4]) == "let " or "".join(LCHAR[POS:POS+4]) == "var ":
                    del LCHAR[POS:POS+3]
                    LCHAR.insert(POS, "auto")
                
                #.append()
                if "".join(LCHAR[POS:POS+8]) == ".append(":
                    del LCHAR[POS:POS+8]
                    LCHAR.insert(POS, ".push_back(")

                #.pop()
                if "".join(LCHAR[POS:POS+5]) == ".pop(":
                    del LCHAR[POS:POS+5]
                    LCHAR.insert(POS, ".pop_back(")

                #True
                if "".join(LCHAR[POS:POS+4]) == "True":
                    del LCHAR[POS:POS+4]
                    LCHAR.insert(POS, "true")

                #False
                if "".join(LCHAR[POS:POS+4]) == "False":
                    del LCHAR[POS:POS+4]
                    LCHAR.insert(POS, "false")

                #elif
                if "".join(LCHAR[POS:POS+4]) == "elif":
                    del LCHAR[POS:POS+4]
                    LCHAR.insert(POS, "else if")

                #nil/NaN
                if "".join(LCHAR[POS:POS+3]) == "nil" or "".join(LCHAR[POS:POS+3]) == "NaN":
                    del LCHAR[POS:POS+3]
                    LCHAR.insert(POS, "nullptr")

                #none/None/null
                if "".join(LCHAR[POS:POS+4]).lower() == "none" or "".join(LCHAR[POS:POS+4]) == "null":
                    del LCHAR[POS:POS+4]
                    LCHAR.insert(POS, "nullptr")

                #nothing
                if "".join(LCHAR[POS:POS+7]).lower() == "nothing":
                    del LCHAR[POS:POS+7]
                    LCHAR.insert(POS, "nullptr")

                #equals --> ==
                if "".join(LCHAR[POS:POS+6]) == "equals":
                    del LCHAR[POS:POS+6]
                    LCHAR.insert(POS, "==")

                condlist = ["if", "elif", "else", "unless"] #list of conditionals
                #is --> =
                if "".join(LCHAR[POS:POS+4]) == " is " and not linestring[0] in condlist:
                    del LCHAR[POS:POS+4]
                    LCHAR.insert(POS, " = ")

                #is --> ==
                if "".join(LCHAR[POS:POS+4]) == " is " and linestring[0] in condlist:
                    del LCHAR[POS:POS+4]
                    LCHAR.insert(POS, " == ")        

                #!is/is! --> !=
                if "".join(LCHAR[POS:POS+3]) == "!is" or "".join(LCHAR[POS:POS+3]) == "is!":
                    del LCHAR[POS:POS+3]
                    LCHAR.insert(POS, "!=")

                #cin()
                if "".join(LCHAR[POS:POS+4]) == "cin(":
                    del LCHAR[POS:POS+4]
                    LCHAR.insert(POS, "std::cin >>")
                    FSYN = True

                #scan()
                if "".join(LCHAR[POS:POS+5]) == "scan(":
                    del LCHAR[POS:POS+5]
                    LCHAR.insert(POS, "std::cin >>")
                    FSYN = True

                #stop
                if "".join(LCHAR[POS:POS+4]) == "stop":
                    del LCHAR[POS:POS+4]
                    LCHAR.insert(POS, "break")

                #println()
                if "".join(LCHAR[POS:POS+8]) == "println(":
                    del LCHAR[POS:POS+8]
                    LCHAR.insert(POS, "std::cout << ")
                    PRN = True

                # ) conversion for println();
                if "".join(LCHAR[POS:POS+1]) == ")" and PRN == True:
                    del LCHAR[POS:POS+1]
                    LCHAR.insert(POS, ' << "\\n"' )
                    PRN = False

            POS += 1

        #Unclosed String error
        if STRIN == True:
            print()
            print(f"Unclosed String on line {LNUM}")
            print(line)
            print("~" * len("".join(LCHAR)))
            print()
            return "fail"

        GRID.append("".join(LCHAR))
    output = "".join(GRID)


    #====================
    #Running the file
    #====================

    #Writing code into .cpp for user to view
    with open("Stryx.cpp", "w") as cppcode:
        cppcode.write(output)

    #terminal stuff to compile code using VSCode's g++
    subprocess.run(["g++", "Stryx.cpp", "-o", "tempStryx"], check=True)

    #Configuring OS stuff 
    exec_command = ["tempStryx.exe"] if sys.platform == "win32" else ["./tempStryx"]

    #Executes compied C++ code
    subprocess.run(exec_command, check=True)

    #cleanup temporary file and .exe
    if os.path.exists("tempStryx"):
        os.remove("tempStryx")
    elif os.path.exists("tempStryx.exe"):
        os.remove("tempStryx.exe")

if __name__ == "__main__":
  import sys

  run(sys.argv[1])