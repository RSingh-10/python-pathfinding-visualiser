import pygame
pygame.init()
import sys
from collections import deque
import heapq
import math


original_width, original_height = 1400, 800
screen = pygame.display.set_mode((original_width, original_height), pygame.RESIZABLE)
aspect_ratio = original_width / original_height
pygame.display.set_caption("Pathfinding Visualiser")
white = (255, 255, 255)
grey = (200, 200, 200)
path = None
path_algorithm = None

base_cell_size = 12
base_padding = 100
rows, cols = 50, 100

cell_size_scaled = base_cell_size
padding_scaled = base_padding

grid = [["empty" for _ in range(cols)] for _ in range(rows)]

start_pos = None
end_pos = None
mouse_down = False
placing_wall = False
draw_mode = 'wall'


def octile(a, b):
    (ar, ac) = a
    (br, bc) = b
    dx = abs(ar - br)
    dy = abs(ac - bc)
    return max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)





def pixel_to_cell(px, py):
    gx = padding_scaled
    gy = padding_scaled
    cs = cell_size_scaled
    if px < gx or py < gy:
        return None
    col = (px - gx) // cs
    row = (py - gy) // cs
    if 0 <= row < rows and 0 <= col < cols:
        return(int(row), int(col))
    return None

def draw_grid(win, grid):
    grid_start_x, grid_start_y = padding_scaled, padding_scaled
    for row in range(rows):
        for col in range(cols):
            x = grid_start_x + col * cell_size_scaled
            y = grid_start_y + row * cell_size_scaled
            rect = pygame.Rect(int(x), int(y), cell_size_scaled, cell_size_scaled)
            if start_pos == (row,col):
                colour = (0,200,0)
            elif end_pos == (row,col):
                colour = (200,0,0)
            elif grid[row][col] == 'wall':
                colour = (0,0,0)
            else:
                colour = white

            pygame.draw.rect(win, colour, rect)
            pygame.draw.rect(win, grey, rect, 1)



def reconstruct_path(came_from, start, end):
    path = []
    current = end
    while current != start:
        path.append(current)
        current = came_from.get(current)
        if current is None:
            return None
    path.append(start)
    path.reverse()
    return path




def a_star(start, end, grid, screen):
    open_heap = []
    entry_count = 0
    
    g_score = {start: 0}
    f_score = {start: octile(start, end)}

    came_from = {}

    heapq.heappush(open_heap, (f_score[start], entry_count, start))
    entry_count += 1

    closed_set = set()

    directions = [(0,1), (0,-1), (1,0), (-1,0), (1,1), (-1,-1), (-1,1), (1,-1)]

    while open_heap:
        current_f, _, current = heapq.heappop(open_heap)

        if current in closed_set:
            continue
            
        if current == end:
            final_path = reconstruct_path(came_from, start, end)

            for (r, c) in final_path:
                pygame.draw.rect(screen, (252, 69, 3), (padding_scaled + c * cell_size_scaled, padding_scaled + r * cell_size_scaled, cell_size_scaled, cell_size_scaled))
                pygame.draw.rect(screen, grey, (padding_scaled + c * cell_size_scaled, padding_scaled + r * cell_size_scaled, cell_size_scaled, cell_size_scaled), 1)
                pygame.display.update()
                pygame.time.delay(67)
            
            return final_path 
        
        closed_set.add(current)
        cr, cc = current

        for dr, dc in directions:
            nr, nc = cr + dr, cc + dc
            neighbour = (nr, nc)

            if not(0 <= nr < rows and 0 <= nc < cols):
                continue

            if grid[nr][nc] == 'wall':
                continue

            cost = 1 if (dr == 0 or dc == 0) else math.sqrt(2)
            tentative_g = g_score.get(current, float('inf')) + cost

            if tentative_g < g_score.get(neighbour, float('inf')):
                came_from[neighbour] = current
                g_score[neighbour] = tentative_g
                f = tentative_g + octile(neighbour, end)
                f_score[neighbour] = f
                heapq.heappush(open_heap, (f, entry_count, neighbour))
                entry_count += 1
                
                pygame.draw.rect(screen, (200,200,200), (padding_scaled + nc * cell_size_scaled, padding_scaled + nr * cell_size_scaled, cell_size_scaled, cell_size_scaled))
                pygame.draw.rect(screen, grey, (padding_scaled + nc * cell_size_scaled, padding_scaled + nr * cell_size_scaled, cell_size_scaled, cell_size_scaled), 1)
                pygame.display.update()
    return None
                



def bfs(start, end, grid, screen):
    queue = deque()
    queue.append(start)

    visited = set()
    visited.add(start)
    
    came_from = {}

    directions = [(0,1), (0,-1), (1,0), (-1,0)]
    while queue:
        current = queue.popleft()
        r, c = current

        if current == end:
            break

        for dr, dc in directions:
            nr = r + dr
            nc = c + dc

            if 0 <= nr < rows and 0 <= nc < cols:
                if grid[nr][nc] == 'wall':
                    continue
                if (nr, nc) in visited:
                    continue

                visited.add((nr, nc))
                queue.append((nr, nc))
                came_from[(nr, nc)] = (r, c)

                pygame.draw.rect(screen, (200,200,200), (padding_scaled + nc * cell_size_scaled, padding_scaled + nr * cell_size_scaled, cell_size_scaled, cell_size_scaled))
                pygame.draw.rect(screen, grey, (padding_scaled + nc * cell_size_scaled, padding_scaled + nr * cell_size_scaled, cell_size_scaled, cell_size_scaled), 1)
                pygame.display.update()
                
    path = []
    current = end

    while current != start:
        path.append(current)
        current = came_from.get(current)

    if current is None:
        return None
    
    path.append(start)
    path.reverse()

    for (r, c) in path:
        pygame.draw.rect(screen, (3, 186, 252), (padding_scaled + c * cell_size_scaled, padding_scaled + r * cell_size_scaled, cell_size_scaled, cell_size_scaled))
        pygame.draw.rect(screen, grey, (padding_scaled + c * cell_size_scaled, padding_scaled + r * cell_size_scaled, cell_size_scaled, cell_size_scaled), 1)
        pygame.display.update()
        pygame.time.delay(67)

    return path


def main():
    global mouse_down, placing_wall, start_pos, end_pos, path, path_found, cell_size_scaled, padding_scaled, screen
    running = True
    while running:
        screen.fill((50, 50, 50))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                new_width = event.w
                new_height = event.h

                if new_width / new_height > aspect_ratio:
                    new_width = int(new_height * aspect_ratio)
                else:
                    new_height = int(new_width / aspect_ratio)
                
                screen = pygame.display.set_mode((new_width, new_height), pygame.RESIZABLE)

                scale = new_width / original_width
                cell_size_scaled = int(base_cell_size * scale)
                padding_scaled = int(base_padding * scale)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                cell = pixel_to_cell(mx,my)
                if cell:
                    row, col = cell
                    if event.button == 1:
                        mouse_down = True
                        if start_pos is None:
                            start_pos = (row,col)
                            path_found = False
                            path = None
                        elif end_pos is None and (row,col) != start_pos:
                            end_pos = (row,col)
                            path_found = False
                            path = None
                        else:
                            placing_wall = True
                            grid[row][col] = 'wall'
                            path_found = False
                            path = None
                    elif event.button == 3:
                        mouse_down = True
                        grid[row][col] = 'empty'
                        if start_pos == (row,col):
                            start_pos = None
                        if end_pos == (row,col):
                            end_pos = None
                        path_found = False
                        path = None
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button in (1,3):
                    mouse_down = False
                    placing_wall = False
            elif event.type == pygame.MOUSEMOTION:
                if mouse_down and placing_wall:
                    mx, my = pygame.mouse.get_pos()
                    cell = pixel_to_cell(mx, my)
                    if cell:
                        r, c = cell
                        if (r, c) != start_pos and (r, c) != end_pos:
                            grid[r][c] = 'wall'
                            path = None
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if start_pos is not None and end_pos is not None:
                        path = bfs(start_pos, end_pos, grid, screen)
                        path_algorithm = 'bfs'
                        path_found = True if path else False
                elif event.key == pygame.K_RETURN:
                    if start_pos is not None and end_pos is not None:
                        path = a_star(start_pos, end_pos, grid, screen)
                        path_algorithm = 'a_star'
                        path_found = True if path else False

        

        draw_grid(screen, grid)

        if path is not None:
            for (r, c) in path:
                if (r, c) == start_pos:
                    colour = (0, 200, 0)
                elif (r, c) == end_pos:
                    colour = (200, 0, 0)
                elif path_algorithm == 'bfs':
                    colour = (3, 186, 252)
                elif path_algorithm == 'a_star':
                    colour = (252, 69, 3)
                pygame.draw.rect(screen,
                                 colour,
                                 (padding_scaled + c * cell_size_scaled,
                                  padding_scaled + r * cell_size_scaled,
                                  cell_size_scaled, cell_size_scaled))
                pygame.draw.rect(screen,
                                 grey,
                                 (padding_scaled + c * cell_size_scaled,
                                  padding_scaled + r * cell_size_scaled,
                                  cell_size_scaled, cell_size_scaled),
                                 1)
        pygame.display.update()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()