#!/usr/bin/env python3
"""Configure and optionally build the project using only bundled dependencies."""
import argparse
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matlab-root", type=Path)
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    build = root / "rebuild"
    eigen_install = build / "eigen-install"
    subprocess.run(["cmake", "-S", str(root / "deps/eigen"), "-B", str(build / "eigen"),
                    "-DBUILD_TESTING=OFF", "-DEIGEN_BUILD_DOC=OFF", "-DCMAKE_POLICY_VERSION_MINIMUM=3.5",
                    "-DCMAKE_Fortran_COMPILER=NOTFOUND",
                    "-DCMAKE_INSTALL_PREFIX=" + str(eigen_install)], check=True)
    subprocess.run(["cmake", "--build", str(build / "eigen"), "--target", "install", "--config", "Release"], check=True)
    jpeg_install = build / "jpeg-install"
    subprocess.run(["cmake", "-S", str(root / "deps/libjpeg-turbo"), "-B", str(build / "jpeg"),
                    "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_POSITION_INDEPENDENT_CODE=ON",
                    "-DCMAKE_POLICY_DEFAULT_CMP0091=NEW",
                    "-DCMAKE_MSVC_RUNTIME_LIBRARY=MultiThreaded$<$<CONFIG:Debug>:Debug>",
                    "-DENABLE_SHARED=OFF", "-DENABLE_STATIC=ON", "-DWITH_TURBOJPEG=ON",
                    "-DWITH_TOOLS=OFF", "-DWITH_TESTS=OFF", "-DWITH_SYSTEM_SPNG=OFF",
                    "-DWITH_SYSTEM_ZLIB=OFF", "-DCMAKE_INSTALL_PREFIX=" + str(jpeg_install)], check=True)
    subprocess.run(["cmake", "--build", str(build / "jpeg"), "--target", "install",
                    "--config", "Release", "--parallel", "2"], check=True)
    command = ["cmake", "-S", str(root / "project"), "-B", str(build / "project"),
               "-DCMAKE_BUILD_TYPE=Release", "-DMEXLIBCZI_BUILD_HELPER_TESTS=ON",
               "-DFETCHCONTENT_FULLY_DISCONNECTED=ON",
               "-DFETCHCONTENT_SOURCE_DIR_LIBCZI=" + str(root / "deps/libczi"),
               "-DFETCHCONTENT_SOURCE_DIR_ZSTD=" + str(root / "deps/zstd"),
               "-DMEXLIBCZI_RAPIDJSON_SOURCE_DIR=" + str(root / "deps/rapidjson"),
               "-DLIBCZI_BUILD_PREFER_EXTERNALPACKAGE_EIGEN3=ON",
               "-DLIBCZI_BUILD_PREFER_EXTERNALPACKAGE_JPEGTURBO=ON",
               "-DCMAKE_PREFIX_PATH=" + str(jpeg_install),
               "-DEigen3_DIR=" + str(eigen_install / "share/eigen3/cmake")]
    if args.matlab_root:
        command.append("-DMatlab_ROOT_DIR=" + str(args.matlab_root.resolve()))
    else:
        command.append("-DMEXLIBCZI_BUILD_MATLABMEX=OFF")
    subprocess.run(command, check=True)
    if args.build or args.test:
        subprocess.run(["cmake", "--build", str(build / "project"), "--config", "Release", "--parallel", "2"], check=True)
    if args.test:
        subprocess.run(["ctest", "--test-dir", str(build / "project"), "-C", "Release", "--output-on-failure", "--no-tests=error"], check=True)


if __name__ == "__main__":
    main()
