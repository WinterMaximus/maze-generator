cmake_minimum_required(VERSION 3.20)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

project(maze-generator VERSION 0.1.0) # Also change pname in flake.nix

aux_source_directory(src SOURCES)
add_executable(${PROJECT_NAME} ${SOURCES})
target_include_directories(${PROJECT_NAME} PRIVATE include/)

install(TARGETS ${PROJECT_NAME} RUNTIME DESTINATION bin)
