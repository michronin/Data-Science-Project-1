# username - MichaelRonin
# id1      - 218159542
# name1    - Michael Ronin
# id2      - 218501138
# name2    - Eyal Ostfeld

class AVLNode(object):
    """
    AVL Tree Node implementation

    @type key: int or None
    @param key: key of the node
    @type value: any
    @param value: data stored in the node
    """

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None
        self.parent = None
        self.height = -1
        self.size = 0
        self.balance_factor = 0  # Balance factor = left.height - right.height

    def is_real_node(self):
        """
        Checks if the node is not a virtual node

        @rtype: bool
        @returns: False if self is a virtual node, True otherwise
        """
        return self.key is not None and self.height != -1

    @staticmethod
    def create_virtual_node(parent):
        """
        Creates a virtual (sentinel) node

        @type parent: AVLNode
        @param parent: parent node
        @rtype: AVLNode
        @returns: a new virtual node
        """
        node = AVLNode(None, None)
        node.parent = parent
        return node


class AVLTree(object):
    """
    AVL Tree implementation with self-balancing properties
    """

    def __init__(self):
        """
        Constructor for an empty AVL tree
        """

        self.root = None
        self.max_node = None
        self.zero_bf_count = 0  # Number of nodes with balance factor 0
        self.total_nodes = 0  # Total number of nodes in the tree

    def search(self, key):
        """
        Searches for a node in the tree with the given key

        @type key: int
        @param key: a key to be searched
        @rtype: AVLNode
        @returns: node corresponding to key or None if not found
        """

        if self.root is None:
            return None

        result = self._search_recursive(self.root, key)
        if result is not None and result.is_real_node():
            return result

        return None

    def _search_recursive(self, node, key):
        """
        Helper method for recursive search

        @type node: AVLNode
        @param node: current node in recursion
        @type key: int
        @param key: key to search for
        @rtype: AVLNode
        @returns: found node or None
        """
        if node is None or not node.is_real_node():
            return node

        if node.key == key:
            return node

        if key < node.key:
            return self._search_recursive(node.left, key)

        return self._search_recursive(node.right, key)

    def insert(self, key, val, start="root"):
        """
        Inserts a new node with key and value into the tree

        @type key: int
        @pre: key currently does not appear in the tree
        @param key: key of item to be inserted
        @type val: any
        @param val: the value of the item
        @param start: can be either "root" or "max"
        @rtype: int
        @returns: number of rebalancing operations due to AVL rebalancing
        """

        # Empty tree case
        if self.root is None:
            node = AVLNode(key, val)
            node.left = AVLNode.create_virtual_node(node)
            node.right = AVLNode.create_virtual_node(node)
            node.height = 0
            node.size = 1
            node.balance_factor = 0
            self.root = node
            self.max_node = node
            self.zero_bf_count = 1
            self.total_nodes = 1
            return 0

        # Find starting point for insertion search
        search_loc = self.root
        if start == "max" and self.max_node is not None:
            search_loc = self._go_up(self.max_node, key)

        # Find insertion location
        add_loc = self._search_recursive(search_loc, key)

        # Create new node
        node = AVLNode(key, val)
        node.left = AVLNode.create_virtual_node(node)
        node.right = AVLNode.create_virtual_node(node)
        node.height = 0
        node.size = 1
        node.balance_factor = 0

        # Connect to parent
        if add_loc is None or not add_loc.is_real_node():
            if add_loc is not None and add_loc.parent is not None:
                node.parent = add_loc.parent

                if add_loc.parent.left == add_loc:
                    add_loc.parent.left = node
                else:
                    add_loc.parent.right = node
            else:
                self.root = node
                node.parent = None
        else:
            node.parent = add_loc
            if key < add_loc.key:
                add_loc.left = node
            else:
                add_loc.right = node

        # Update counters
        self.zero_bf_count += 1
        self.total_nodes += 1

        # Update max node if needed
        if self.max_node is None or key > self.max_node.key:
            self.max_node = node

        # Update heights and perform rotations
        return self._update_after_insert(node.parent)

    def _go_up(self, node, key):
        """
        Helper method to find appropriate ancestor node for insertion

        @type node: AVLNode
        @param node: starting node
        @type amount_of_nodes: int
        @param amount_of_nodes: minimum subtree size needed
        @rtype: AVLNode
        @returns: appropriate node to start search from
        """
        if node is None:
            return self.root




        if node.parent is not None:
            if node.parent.key < node.key and node.parent.key < key:
                return node
            if node.parent.key > node.key and node.parent.key > key:
                return node

            return self._go_up(node.parent, key)

        return self.root

    def _update_after_insert(self, node):
        """
        Updates tree heights and balances after an insertion

        @type node: AVLNode
        @param node: start node for updates
        @rtype: int
        @returns: number of rotations performed
        """
        counter = 0
        while node is not None:
            old_height = node.height
            old_bf = node.balance_factor

            # Update height and size
            height_changed = self._update_height_and_size(node)

            # Update balance factor
            new_bf = self._calculate_balance_factor(node)

            # Update zero_bf_count if balance factor changes to/from 0
            if old_bf == 0 and new_bf != 0:
                self.zero_bf_count -= 1
            elif old_bf != 0 and new_bf == 0:
                self.zero_bf_count += 1

            node.balance_factor = new_bf

            # Check if rebalancing is needed
            if abs(new_bf) == 2:
                rotations = self._rotate(node, new_bf)
                counter += rotations
                # No need to continue after rotation if height hasn't changed
                if node.height == old_height:
                    break
            else:
                # Only count height changes if no rotations occurred
                counter += height_changed

            # If height hasn't changed, we can stop updating upwards
            if node.height == old_height:
                break

            node = node.parent

        return counter

    def _update_height_and_size(self, node):
        """
        Updates height and size of a node based on its children

        @type node: AVLNode
        @param node: node to update
        @rtype: int
        @returns: 1 if the height has changed, 0 otherwise
        """
        if node is None:
            return 0

        old_height = node.height

        left_height = node.left.height if node.left and node.left.is_real_node() else -1
        right_height = node.right.height if node.right and node.right.is_real_node() else -1
        node.height = max(left_height, right_height) + 1

        left_size = node.left.size if node.left and node.left.is_real_node() else 0
        right_size = node.right.size if node.right and node.right.is_real_node() else 0
        node.size = left_size + right_size + 1

        return 1 if node.height != old_height else 0

    def _calculate_balance_factor(self, node):
        """
        Calculates balance factor for a node

        @type node: AVLNode
        @param node: node to calculate balance factor for
        @rtype: int
        @returns: balance factor (left.height - right.height)
        """
        if node is None:
            return 0

        left_height = node.left.height if node.left and node.left.is_real_node() else -1
        right_height = node.right.height if node.right and node.right.is_real_node() else -1
        return left_height - right_height

    def _rotate(self, node, bf):
        """
        Performs appropriate rotation based on balance factor

        @type node: AVLNode
        @param node: unbalanced node
        @type bf: int
        @param bf: balance factor of the node
        @rtype: int
        @returns: number of rotations performed
        """
        if bf == 2:  # Left subtree is higher
            left_left_height = node.left.left.height if node.left and node.left.left and node.left.left.is_real_node() else -1
            left_right_height = node.left.right.height if node.left and node.left.right and node.left.right.is_real_node() else -1

            if left_left_height >= left_right_height:
                self._rotate_right(node)
                return 1
            else:
                self._rotate_left_right(node)
                return 2
        elif bf == -2:  # Right subtree is higher
            right_right_height = node.right.right.height if node.right and node.right.right and node.right.right.is_real_node() else -1
            right_left_height = node.right.left.height if node.right and node.right.left and node.right.left.is_real_node() else -1

            if right_right_height >= right_left_height:
                self._rotate_left(node)
                return 1
            else:
                self._rotate_right_left(node)
                return 2
        return 0

    def _rotate_right(self, node):
        """
        Performs right rotation

        @type node: AVLNode
        @param node: node to rotate around
        """
        if node is None or not node.left:
            return

        # Save old balance factors
        old_node_bf = node.balance_factor
        old_left_bf = node.left.balance_factor

        # Perform rotation
        new_root = node.left
        node.left = new_root.right

        if new_root.right:
            new_root.right.parent = node

        new_root.right = node
        new_root.parent = node.parent
        node.parent = new_root

        if node.left:
            node.left.parent = node

        # Update parent pointers
        if new_root.parent:
            if new_root.parent.left == node:
                new_root.parent.left = new_root
            else:
                new_root.parent.right = new_root
        else:
            self.root = new_root

        # Update heights and sizes
        self._update_height_and_size(node)
        self._update_height_and_size(new_root)

        # Update balance factors
        node.balance_factor = self._calculate_balance_factor(node)
        new_root.balance_factor = self._calculate_balance_factor(new_root)

        # Update zero_bf_count
        if old_node_bf == 0:
            self.zero_bf_count -= 1
        if old_left_bf == 0:
            self.zero_bf_count -= 1
        if node.balance_factor == 0:
            self.zero_bf_count += 1
        if new_root.balance_factor == 0:
            self.zero_bf_count += 1

    def _rotate_left(self, node):
        """
        Performs left rotation

        @type node: AVLNode
        @param node: node to rotate around
        """
        if node is None or not node.right:
            return

        # Save old balance factors
        old_node_bf = node.balance_factor
        old_right_bf = node.right.balance_factor

        # Perform rotation
        new_root = node.right
        node.right = new_root.left

        if new_root.left:
            new_root.left.parent = node

        new_root.left = node
        new_root.parent = node.parent
        node.parent = new_root

        if node.right:
            node.right.parent = node

        # Update parent pointers
        if new_root.parent:
            if new_root.parent.left == node:
                new_root.parent.left = new_root
            else:
                new_root.parent.right = new_root
        else:
            self.root = new_root

        # Update heights and sizes
        self._update_height_and_size(node)
        self._update_height_and_size(new_root)

        # Update balance factors
        node.balance_factor = self._calculate_balance_factor(node)
        new_root.balance_factor = self._calculate_balance_factor(new_root)

        # Update zero_bf_count
        if old_node_bf == 0:
            self.zero_bf_count -= 1
        if old_right_bf == 0:
            self.zero_bf_count -= 1
        if node.balance_factor == 0:
            self.zero_bf_count += 1
        if new_root.balance_factor == 0:
            self.zero_bf_count += 1

    def _rotate_left_right(self, node):
        """
        Performs left-right double rotation

        @type node: AVLNode
        @param node: node to rotate around
        """
        if node is None or not node.left or not node.left.right:
            return

        self._rotate_left(node.left)
        self._rotate_right(node)

    def _rotate_right_left(self, node):
        """
        Performs right-left double rotation

        @type node: AVLNode
        @param node: node to rotate around
        """
        if node is None or not node.right or not node.right.left:
            return

        self._rotate_right(node.right)
        self._rotate_left(node)

    def delete(self, node):
        """
        Deletes node from the tree

        @type node: AVLNode
        @pre: node is a real pointer to a node in self
        @rtype: int
        @returns: number of rebalancing operations due to AVL rebalancing
        """
        # If node doesn't exist or is not a real node
        if node is None or not node.is_real_node():
            return 0

        # Update count tracking
        self.total_nodes -= 1
        if node.balance_factor == 0:
            self.zero_bf_count -= 1

        # Track the node to start rebalancing from
        rebalance_start = None

        # Case 1: Node is a leaf (has no children)
        if (not node.left or not node.left.is_real_node()) and (not node.right or not node.right.is_real_node()):
            if node == self.root:
                self.root = None
                self.max_node = None
                return 0
            else:
                rebalance_start = node.parent
                if node.parent.left == node:
                    node.parent.left = AVLNode.create_virtual_node(node.parent)
                else:
                    node.parent.right = AVLNode.create_virtual_node(node.parent)

        # Case 2: Node has only right child
        elif not node.left or not node.left.is_real_node():
            child = node.right
            if node == self.root:
                self.root = child
                child.parent = None
            else:
                rebalance_start = node.parent
                if node.parent.left == node:
                    node.parent.left = child
                else:
                    node.parent.right = child
                child.parent = node.parent

        # Case 3: Node has only left child
        elif not node.right or not node.right.is_real_node():
            child = node.left
            if node == self.root:
                self.root = child
                child.parent = None
            else:
                rebalance_start = node.parent
                if node.parent.left == node:
                    node.parent.left = child
                else:
                    node.parent.right = child
                child.parent = node.parent

        # Case 4: Node has two children
        else:
            # Find successor (minimum value in right subtree)
            successor = self._find_min(node.right)

            # Track original balance factor for rebalancing
            if successor.balance_factor == 0:
                self.zero_bf_count -= 1

            # Remember the parent for rebalancing
            if successor.parent != node:
                rebalance_start = successor.parent

                # Replace successor with its right child
                if successor.right and successor.right.is_real_node():
                    successor.parent.left = successor.right
                    successor.right.parent = successor.parent
                else:
                    successor.parent.left = AVLNode.create_virtual_node(successor.parent)

                # Successor takes node's right child
                successor.right = node.right
                node.right.parent = successor
            else:
                # Successor is direct child of node
                rebalance_start = successor

            # Connect successor to node's left child
            successor.left = node.left
            node.left.parent = successor

            # Put successor in node's position
            successor.parent = node.parent

            # Update balance factor
            successor.balance_factor = self._calculate_balance_factor(successor)
            if successor.balance_factor == 0:
                self.zero_bf_count += 1

            # Connect successor to the tree
            if node == self.root:
                self.root = successor
            else:
                if node.parent.left == node:
                    node.parent.left = successor
                else:
                    node.parent.right = successor

        # Update max if needed
        if self.max_node == node:
            if self.root is None:
                self.max_node = None
            else:
                self.max_node = self._find_max(self.root)

        # Update heights and perform rotations
        return self._update_after_delete(rebalance_start)

    def _update_after_delete(self, node):
        """
        Updates tree after deletion and performs rotations if needed

        @type node: AVLNode
        @param node: start node for updates
        @rtype: int
        @returns: number of rotations performed
        """
        counter = 0

        while node is not None:
            old_height = node.height
            old_bf = node.balance_factor

            # Update height and size
            height_changed = self._update_height_and_size(node)

            # Calculate new balance factor
            new_bf = self._calculate_balance_factor(node)

            # Update zero_bf_count if balance factor changes to/from 0
            if old_bf == 0 and new_bf != 0:
                self.zero_bf_count -= 1
            elif old_bf != 0 and new_bf == 0:
                self.zero_bf_count += 1

            node.balance_factor = new_bf

            # Check balance factor for rotation
            if abs(new_bf) == 2:
                rotations = self._rotate(node, new_bf)
                counter += rotations
            else:
                # Only count height changes if no rotations occurred
                counter += height_changed

            # If height hasn't changed, we can stop updating upwards
            if node.height == old_height:
                break

            node = node.parent

        return counter

    def _find_min(self, node):
        """
        Find node with minimum key in subtree

        @type node: AVLNode
        @param node: root of the subtree
        @rtype: AVLNode
        @returns: node with minimum key
        """
        if node is None:
            return None

        current = node
        while current.left and current.left.is_real_node():
            current = current.left
        return current

    def _find_max(self, node):
        """
        Find node with maximum key in subtree

        @type node: AVLNode
        @param node: root of the subtree
        @rtype: AVLNode
        @returns: node with maximum key
        """
        if node is None:
            return None

        current = node
        while current.right and current.right.is_real_node():
            current = current.right
        return current

    def avl_to_array(self):
        """
        Returns an array representing dictionary

        @rtype: list
        @returns: a sorted list according to key of tuples (key, value)
        """
        if self.root is None:
            return []
        return self._avl_to_array_rec(self.root, [])

    def _avl_to_array_rec(self, node, arr):
        """
        Helper method for in-order traversal to build sorted array

        @type node: AVLNode
        @param node: current node in traversal
        @type arr: list
        @param arr: accumulating list of (key, value) tuples
        @rtype: list
        @returns: updated list
        """
        if node and node.is_real_node():
            self._avl_to_array_rec(node.left, arr)
            arr.append((node.key, node.value))
            self._avl_to_array_rec(node.right, arr)
        return arr

    def size(self):
        """
        Returns the number of items in dictionary

        @rtype: int
        @returns: the number of items in dictionary
        """
        return self.total_nodes

    def get_root(self):
        """
        Returns the root of the tree representing the dictionary

        @rtype: AVLNode
        @returns: the root, None if the dictionary is empty
        """
        return self.root

    def get_amir_balance_factor(self):
        """
        Gets Amir's suggestion of balance factor

        @rtype: float
        @returns: the proportion of nodes which have balance factor equals to 0
        """
        if self.total_nodes == 0:
            return 0
        return self.zero_bf_count / self.total_nodes