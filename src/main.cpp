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

int main() {
  int **maze = genmaze();
  for (int i = 0; i < 25; i++) {
    for (int j = 0; j < 25; j++)
      cout << maze[i][j] << ", ";
    cout << '\n';
  }
  delete maze;
  return 0;
}
