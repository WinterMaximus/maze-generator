#pragma once
#include <iostream>
using namespace std;

enum class direction { up, right, down, left };

enum class map_entry {
  unknown,
  blocked,
  safe,
};

struct point {
  int x, y;
};

inline ostream &operator<<(ostream &os, map_entry entry) {
  return os << static_cast<underlying_type_t<map_entry>>(entry);
}

class Map {
public:
  Map(int size);
  ~Map() { delete map; }
  void set_point(int x, int y, map_entry val) { map[y][x] = val; }
  void set_current(map_entry val) { map[pos.y][pos.x] = val; }
  void print_maze();

private:
  int size;
  map_entry **map;
  point pos;
  point last_cp;
  direction facing;
};
