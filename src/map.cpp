#include "map.h"
#include <iostream>
using namespace std;

Map::Map(int size) {
  size = size;
  map = new int *[size];
  for (int i = 0; i < size; i++) {
    map[i] = new int[size];
    for (int j = 0; j < size; j++) {
      map[i][j] = 0;
    }
  }
}

void Map::print_maze() {
  for (int i = 0; i < 25; i++) {
    for (int j = 0; j < 25; j++)
      cout << map[i][j] << ", ";
    cout << '\n';
  }
}
