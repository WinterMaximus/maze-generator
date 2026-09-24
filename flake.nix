{
  description = "C/CPP dev flake";
  inputs = {
    nixpkgs.url = "nixpkgs/nixos-unstable";
  };
  outputs = {nixpkgs, ...}: let
    system = "x86_64-linux";
    pkgs = nixpkgs.legacyPackages.${system};
    pname = "maze-generator"; # Also change in CMakeLists.txt
    version = "0.1.0";
    src = ./.;
    linux = pkgs.clangStdenv.mkDerivation {
      inherit pname;
      inherit version;
      inherit src;
      nativeBuildInputs = [pkgs.cmake];
      cmakeFlags = [
        "-DCMAKE_BUILD_TYPE=Release"
      ];
      buildInputs = [
        # Librarys/Deps
      ];
    };
    winPkgs = pkgs.pkgsCross.mingwW64.clangStdenv;
    windows = winPkgs.stdenv.mkDerivation {
      inherit pname;
      inherit version;
      inherit src;
      nativeBuildInputs = [winPkgs.buildPackages.cmake];
      cmakeFlags = [
        "-DCMAKE_BUILD_TYPE=Release"
        "-DCMAKE_SYSTEM_NAME=Windows"
      ];
      buildInputs = [
        # Librarys/Deps (for windows)
      ];
    };
  in {
    packages.${system} = {
      default = linux;
      linux = linux;
      windows = windows;
    };

    devShells.${system}.default = pkgs.mkShell.override {stdenv = pkgs.clangStdenv;} {
      packages = with pkgs; [
        clang-tools
        cmake
        (pkgs.writeShellScriptBin "run" ''
          cmake -B build
          cmake --build build
          ./build/${pname}
        '') # For debug
        (pkgs.writeShellScriptBin "build" "nix build .#linux")
        (pkgs.writeShellScriptBin "build-win" "nix build .#windows")
        (pkgs.writeShellScriptBin "nix-run" "nix run .#linux")
        (pkgs.writeShellScriptBin "fmt" ''
          clang-format-unwrapped -i ./src/*.cpp
          clang-format-unwrapped -i ./include/*.h
        '')
      ];
      shellHook = ''
        cmake -B build
        echo "Entering c++ environment"
      '';
    };
  };
}
