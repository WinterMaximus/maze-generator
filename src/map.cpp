#include "map.h"
#include <iostream>
using namespace std;

Map::Map(int size) {
  size = size;
  map = new map_entry *[size];
  for (int i = 0; i < size; i++) {
    map[i] = new map_entry[size];
    for (int j = 0; j < size; j++) {
      map[i][j] = map_entry::unknown;
    }
  }
  facing = direction::up;
  pos = {size / 2, size / 2};
  last_cp = pos;
  set_current(map_entry::safe);
}

void Map::print_maze() {
  for (int i = 0; i < 25; i++) {
    for (int j = 0; j < 25; j++)
      cout << map[i][j] << ", ";
    cout << '\n';
  }
}
