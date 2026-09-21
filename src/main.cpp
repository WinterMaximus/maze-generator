#include <iostream>
using namespace std;

int **genmaze() {
  int **maze = new int *[25];
  for (int i = 0; i < 25; i++) {
    maze[i] = new int[25];
    for (int j = 0; j < 25; j++) {
      maze[i][j] = 0;
    }
  }
  return maze;
}

void print_maze(int **maze) {
  for (int i = 0; i < 25; i++) {
    for (int j = 0; j < 25; j++)
      cout << maze[i][j] << ", ";
    cout << '\n';
  }
}

void set_point(int **maze, int x, int y, int val) { maze[y][x] = val; }

int main() {
  int **maze = genmaze();
  print_maze(maze);
  delete maze;
  return 0;
}
