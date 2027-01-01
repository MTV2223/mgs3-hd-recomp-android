# MGS3 from the HD Collection, recompiled with ReXGlue.
cmake_minimum_required(VERSION 3.25)
project(mgs3 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(rexglue 0.16.0 REQUIRED CONFIG)
rexglue_project(mgs3 OUTPUT_DIR generated/mgs3)
include(../common/recomp.cmake)
# The two MSX games.
set(DLL_TARGETS mgs3_mg1 mgs3_mg2)
recomp_game(mgs3 LABEL "MGS3 HD Recomp" VERSION 0.14 VERSION_CODE 14)
