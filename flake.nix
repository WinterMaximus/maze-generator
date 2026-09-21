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
    linux = pkgs.stdenv.mkDerivation {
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
    winPkgs = pkgs.pkgsCross.mingwW64;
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

    devShells.${system}.default = pkgs.mkShell {
      packages = with pkgs; [
        gcc
        clang-tools
        cmake
        (pkgs.writeShellScriptBin "run" ''
          cmake -B build
          cmake --build build
          ./build/${pname}
        '') # For debug
        (pkgs.writeShellScriptBin "build" ''
          rm -rf build
          nix build .#linux
        '')
        (pkgs.writeShellScriptBin "build-win" ''
          rm -rf build
          nix build .#windows
        '')
        (pkgs.writeShellScriptBin "run-nix" ''
          rm -rf build
          nix run .#linux
        '')
      ];
      shellHook = ''
        echo "Entering c++ environment"
      '';
    };
  };
}
