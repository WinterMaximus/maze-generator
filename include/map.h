#pragma once

class Map {
public:
  Map(int size);
  ~Map() { delete map; }
  void set_point(int x, int y, int val) { map[y][x] = val; }
  void print_maze();

private:
  int size;
  int **map;
};
