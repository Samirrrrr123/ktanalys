from collections import deque, defaultdict

class DependencyGraph:
    def __init__(self):
        self.graph = defaultdict(list)
        self.in_degree = defaultdict(int)
        self.components = set()
    
    def add_component(self, name):
        self.components.add(name)
        if name not in self.graph:
            self.graph[name] = []
        if name not in self.in_degree:
            self.in_degree[name] = 0
    
    def add_dependency(self, from_comp, to_comp):
        self.add_component(from_comp)
        self.add_component(to_comp)
        self.graph[from_comp].append(to_comp)
        self.in_degree[to_comp] += 1
    
    def is_acyclic(self):
        return self.get_topological_order() is not None
    
    def get_topological_order(self):
        in_degree_copy = self.in_degree.copy()
        queue = deque([c for c in self.components if in_degree_copy[c] == 0])
        result = []
        
        while queue:
            node = queue.popleft()
            result.append(node)
            for neighbor in self.graph[node]:
                in_degree_copy[neighbor] -= 1
                if in_degree_copy[neighbor] == 0:
                    queue.append(neighbor)
        
        if len(result) != len(self.components):
            return None
        return result

class DependencyAnalyzer:
    def __init__(self, graph):
        self.graph = graph
    
    def find_dependencies_bfs(self, start):
        if start not in self.graph.components:
            return []
        
        visited = set()
        queue = deque([start])
        levels = []
        visited.add(start)
        
        while queue:
            level_size = len(queue)
            current_level = []
            
            for _ in range(level_size):
                node = queue.popleft()
                for neighbor in self.graph.graph[node]:
                    if neighbor not in visited:
                        current_level.append(neighbor)
                        visited.add(neighbor)
            
            if current_level:
                levels.append(current_level)
                queue.extend(current_level)
        
        return levels
    
    def find_dependencies_dfs(self, start):
        if start not in self.graph.components:
            return set()
        
        visited = set()
        stack = [start]
        
        while stack:
            node = stack.pop()
            for neighbor in self.graph.graph[node]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append(neighbor)
        
        return visited
    
    def find_dependencies_dfs_recursive(self, start):
        result = set()
        
        def dfs(node):
            for neighbor in self.graph.graph[node]:
                if neighbor not in result:
                    result.add(neighbor)
                    dfs(neighbor)
        
        dfs(start)
        return result

def load_dependencies_from_file(filename):
    graph = DependencyGraph()
    try:
        with open(filename, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or 'зависит от' not in line:
                    continue
                
                parts = line.split('зависит от')
                if len(parts) != 2:
                    continue
                
                component = parts[0].strip()
                deps = [d.strip() for d in parts[1].split(',') if d.strip()]
                
                for dep in deps:
                    graph.add_dependency(component, dep)
    except FileNotFoundError:
        pass
    
    return graph

def main():
    print("=" * 60)
    print("АНАЛИЗ ЗАВИСИМОСТЕЙ В ПРОЕКТЕ")
    print("=" * 60)
    
    graph = DependencyGraph()
    
    graph.add_dependency("A", "B")
    graph.add_dependency("A", "C")
    graph.add_dependency("B", "D")
    graph.add_dependency("C", "D")
    graph.add_dependency("C", "E")
    graph.add_dependency("E", "B")
    
    analyzer = DependencyAnalyzer(graph)
    
    print("\n1. Топологическая сортировка:")
    order = graph.get_topological_order()
    if order:
        print(f"   Порядок сборки: {order}")
    else:
        print("   Ошибка: Обнаружен цикл!")
    
    print(f"\n2. Проверка на ацикличность: {graph.is_acyclic()}")
    
    print("\n3. Поиск зависимостей BFS для 'A':")
    bfs_result = analyzer.find_dependencies_bfs("A")
    for i, level in enumerate(bfs_result):
        print(f"   Уровень {i+1}: {level}")
    
    print("\n4. Поиск зависимостей DFS для 'A':")
    dfs_result = analyzer.find_dependencies_dfs("A")
    print(f"   Все зависимости: {sorted(dfs_result)}")
    
    print("\n5. Дополнительные проверки:")
    test_components = ["A", "B", "C", "D", "E"]
    for comp in test_components:
        dfs_set = analyzer.find_dependencies_dfs(comp)
        print(f"   {comp}: зависит от {len(dfs_set)} компонентов")
    
    print("\n6. Тест с циклической зависимостью:")
    cyclic_graph = DependencyGraph()
    cyclic_graph.add_dependency("X", "Y")
    cyclic_graph.add_dependency("Y", "Z")
    cyclic_graph.add_dependency("Z", "X")
    
    cyclic_order = cyclic_graph.get_topological_order()
    print(f"   Граф X→Y→Z→X: {'Обнаружен цикл' if cyclic_order is None else 'Корректный'}")

if __name__ == "__main__":
    main()