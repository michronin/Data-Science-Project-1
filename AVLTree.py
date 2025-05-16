class AVLNode(object):
    """Constructor, you are allowed to add more fields.

    @type key: int or None
    @param key: key of your node
    @type value: string
    @param value: data of your node
    """

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None
        self.parent = None
        self.height = -1
        self.size = 0
        # Balance factor = left.height - right.height
        self.balance_factor = 0

    """returns whether self is not a virtual node 

    @rtype: bool
    @returns: False if self is a virtual node, True otherwise.
    """

    def is_real_node(self):
        return self.key is not None and self.height != -1

    @staticmethod
    def create_virtual_node(parent):
        node = AVLNode(None, None)
        node.parent = parent
        return node

class AVLTree(object):
    """Helper Functions"""

    def search_rec_root(self, node: AVLNode, key):
        if node is None or not node.is_real_node():
            return node

        if node.key == key:
            return node

        if key < node.key:
            return self.search_rec_root(node.left, key)

        return self.search_rec_root(node.right, key)

    def go_up(self, beginning, amount_of_nodes):
        if beginning is None:
            return self.root

        if beginning.size >= amount_of_nodes:
            return beginning

        if beginning.parent is not None:
            return self.go_up(beginning.parent, amount_of_nodes)

        return self.root

    """
    Constructor, you are allowed to add more fields.
    """

    def __init__(self):
        self.root = None
        self.maxNode = None
        # Track number of nodes with balance factor 0
        self.zero_bf_count = 0
        # Track total number of nodes
        self.total_nodes = 0

    """searches for a node in the dictionary corresponding to the key

    @type key: int
    @param key: a key to be searched
    @rtype: AVLNode
    @returns: node corresponding to key
    """

    def search(self, key):
        if self.root is None:
            return None

        re = self.search_rec_root(self.root, key)
        if re is not None and re.is_real_node():
            return re

        return None

    """inserts a new node into the dictionary with corresponding key and value

    @type key: int
    @pre: key currently does not appear in the dictionary
    @param key: key of item that is to be inserted to self
    @type val: string
    @param val: the value of the item
    @param start: can be either "root" or "max"
    @rtype: int
    @returns: the number of rebalancing operation due to AVL rebalancing
    """

    def insert(self, key, val, start="root"):
        # Empty tree case
        if self.root is None:
            node = AVLNode(key, val)
            node.right = AVLNode.create_virtual_node(node)
            node.left = AVLNode.create_virtual_node(node)
            node.parent = None
            node.height = 0
            node.size = 1
            node.balance_factor = 0
            self.root = node
            self.maxNode = node
            self.zero_bf_count = 1
            self.total_nodes = 1
            return 0

        # Check if key already exists
        existing_node = self.search(key)
        if existing_node is not None:
            # Key already exists, handle according to requirements
            # (here we just update the value and return 0 rotations)
            existing_node.value = val
            return 0

        search_loc = self.root
        if start == "max" and self.maxNode is not None:
            search_loc = self.go_up(self.maxNode, abs(self.maxNode.key - key) + 1)

        add_loc = self.search_rec_root(search_loc, key)

        # Create new node
        node = AVLNode(key, val)
        node.right = AVLNode.create_virtual_node(node)
        node.left = AVLNode.create_virtual_node(node)
        node.height = 0
        node.size = 1
        node.balance_factor = 0

        # Connect to parent
        if add_loc is None or not add_loc.is_real_node():
            # This handles the case where search_rec_root returned a virtual node
            if add_loc is not None and add_loc.parent is not None:
                node.parent = add_loc.parent

                if add_loc.parent.left == add_loc:
                    add_loc.parent.left = node
                else:
                    add_loc.parent.right = node
            else:
                # This shouldn't happen with a non-empty tree, but handle it just in case
                self.root = node
                node.parent = None
        else:
            # This shouldn't happen if key doesn't already exist in the tree
            # But handle it gracefully by inserting in the appropriate position
            node.parent = add_loc
            if key < add_loc.key:
                add_loc.left = node
            else:
                add_loc.right = node

        # Update counters
        self.zero_bf_count += 1
        self.total_nodes += 1

        # Update max node if needed
        if self.maxNode is None or key > self.maxNode.key:
            self.maxNode = node

        # Update heights and perform rotations
        return self.update_insert(node.parent)

    def update_insert(self, node):
        rotations = 0
        while node is not None:
            old_height = node.height
            old_bf = node.balance_factor

            # Update height and size
            left_height = node.left.height if node.left is not None and node.left.is_real_node() else -1
            right_height = node.right.height if node.right is not None and node.right.is_real_node() else -1
            node.height = max(left_height, right_height) + 1

            left_size = node.left.size if node.left is not None and node.left.is_real_node() else 0
            right_size = node.right.size if node.right is not None and node.right.is_real_node() else 0
            node.size = left_size + right_size + 1

            # Update balance factor
            new_bf = left_height - right_height

            # Update zero_bf_count if balance factor changes to/from 0
            if old_bf == 0 and new_bf != 0:
                self.zero_bf_count -= 1
            elif old_bf != 0 and new_bf == 0:
                self.zero_bf_count += 1

            node.balance_factor = new_bf

            # Check if rebalancing is needed
            if abs(new_bf) == 2:
                rotations += self.rotate(node, new_bf)
                # No need to continue after rotation if height hasn't changed
                if node.height == old_height:
                    break

            # If height hasn't changed, we can stop updating upwards
            if node.height == old_height:
                break

            node = node.parent

        return rotations

    def rotate(self, node, bf):
        if bf == 2:  # Left subtree is higher
            left_left_height = node.left.left.height if node.left is not None and node.left.left is not None else -1
            left_right_height = node.left.right.height if node.left is not None and node.left.right is not None else -1

            if left_left_height >= left_right_height:
                self.rotate_right(node)
                return 1
            else:
                self.rotate_left_right(node)
                return 2
        elif bf == -2:  # Right subtree is higher
            right_right_height = node.right.right.height if node.right is not None and node.right.right is not None else -1
            right_left_height = node.right.left.height if node.right is not None and node.right.left is not None else -1

            if right_right_height >= right_left_height:
                self.rotate_left(node)
                return 1
            else:
                self.rotate_right_left(node)
                return 2
        return 0

    def rotate_right(self, node):
        if node is None or node.left is None:
            return

        # Save old balance factors
        old_node_bf = node.balance_factor
        old_left_bf = node.left.balance_factor

        new_root = node.left
        node.left = new_root.right

        if new_root.right is not None:
            new_root.right.parent = node

        new_root.right = node
        new_root.parent = node.parent
        node.parent = new_root

        if node.left is not None:
            node.left.parent = node

        if new_root.parent is not None:
            if new_root.parent.left == node:
                new_root.parent.left = new_root
            else:
                new_root.parent.right = new_root
        else:
            self.root = new_root

        # Update heights and sizes
        left_height = node.left.height if node.left is not None and node.left.is_real_node() else -1
        right_height = node.right.height if node.right is not None and node.right.is_real_node() else -1
        node.height = max(left_height, right_height) + 1

        left_size = node.left.size if node.left is not None and node.left.is_real_node() else 0
        right_size = node.right.size if node.right is not None and node.right.is_real_node() else 0
        node.size = left_size + right_size + 1

        left_height = new_root.left.height if new_root.left is not None and new_root.left.is_real_node() else -1
        right_height = new_root.right.height if new_root.right is not None and new_root.right.is_real_node() else -1
        new_root.height = max(left_height, right_height) + 1

        left_size = new_root.left.size if new_root.left is not None and new_root.left.is_real_node() else 0
        right_size = new_root.right.size if new_root.right is not None and new_root.right.is_real_node() else 0
        new_root.size = left_size + right_size + 1

        # Update balance factors
        node.balance_factor = left_height - right_height
        new_root.balance_factor = (new_root.left.height if new_root.left is not None and new_root.left.is_real_node() else -1) - node.height

        # Update zero_bf_count
        if old_node_bf == 0:
            self.zero_bf_count -= 1
        if old_left_bf == 0:
            self.zero_bf_count -= 1
        if node.balance_factor == 0:
            self.zero_bf_count += 1
        if new_root.balance_factor == 0:
            self.zero_bf_count += 1

    def rotate_left(self, node):
        if node is None or node.right is None:
            return

        # Save old balance factors
        old_node_bf = node.balance_factor
        old_right_bf = node.right.balance_factor

        new_root = node.right
        node.right = new_root.left

        if new_root.left is not None:
            new_root.left.parent = node

        new_root.left = node
        new_root.parent = node.parent
        node.parent = new_root

        if node.right is not None:
            node.right.parent = node

        if new_root.parent is not None:
            if new_root.parent.left == node:
                new_root.parent.left = new_root
            else:
                new_root.parent.right = new_root
        else:
            self.root = new_root

        # Update heights and sizes
        left_height = node.left.height if node.left is not None and node.left.is_real_node() else -1
        right_height = node.right.height if node.right is not None and node.right.is_real_node() else -1
        node.height = max(left_height, right_height) + 1

        left_size = node.left.size if node.left is not None and node.left.is_real_node() else 0
        right_size = node.right.size if node.right is not None and node.right.is_real_node() else 0
        node.size = left_size + right_size + 1

        left_height = new_root.left.height if new_root.left is not None and new_root.left.is_real_node() else -1
        right_height = new_root.right.height if new_root.right is not None and new_root.right.is_real_node() else -1
        new_root.height = max(left_height, right_height) + 1

        left_size = new_root.left.size if new_root.left is not None and new_root.left.is_real_node() else 0
        right_size = new_root.right.size if new_root.right is not None and new_root.right.is_real_node() else 0
        new_root.size = left_size + right_size + 1

        # Update balance factors
        node.balance_factor = left_height - right_height
        new_root.balance_factor = node.height - (new_root.right.height if new_root.right is not None and new_root.right.is_real_node() else -1)

        # Update zero_bf_count
        if old_node_bf == 0:
            self.zero_bf_count -= 1
        if old_right_bf == 0:
            self.zero_bf_count -= 1
        if node.balance_factor == 0:
            self.zero_bf_count += 1
        if new_root.balance_factor == 0:
            self.zero_bf_count += 1

    def rotate_left_right(self, node):
        if node is None or node.left is None or node.left.right is None:
            return

        # Save the initial balance factors
        old_left_bf = node.left.balance_factor
        old_left_right_bf = node.left.right.balance_factor

        self.rotate_left(node.left)
        self.rotate_right(node)

    def rotate_right_left(self, node):
        if node is None or node.right is None or node.right.left is None:
            return

        # Save the initial balance factors
        old_right_bf = node.right.balance_factor
        old_right_left_bf = node.right.left.balance_factor

        self.rotate_right(node.right)
        self.rotate_left(node)

    """deletes node from the dictionary
    
    @type node: AVLNode
    @pre: node is a real pointer to a node in self
    @rtype: int
    @returns: the number of rebalancing operation due to AVL rebalancing
    """

    def delete(self, node):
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
        if (node.left is None or not node.left.is_real_node()) and (node.right is None or not node.right.is_real_node()):
            if node == self.root:
                self.root = None
                self.maxNode = None
                return 0
            else:
                rebalance_start = node.parent
                if node.parent.left == node:
                    node.parent.left = AVLNode.create_virtual_node(node.parent)
                else:
                    node.parent.right = AVLNode.create_virtual_node(node.parent)

        # Case 2: Node has only right child
        elif node.left is None or not node.left.is_real_node():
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
        elif node.right is None or not node.right.is_real_node():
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
            successor = self.find_min(node.right)

            # Track original balance factor and position for rebalancing
            if successor.balance_factor == 0:
                self.zero_bf_count -= 1

            # Remember the parent for rebalancing
            if successor.parent != node:
                rebalance_start = successor.parent

                # Replace successor with its right child
                if successor.right is not None and successor.right.is_real_node():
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

            # Update balance factor (will be refined in update_delete)
            successor.balance_factor = successor.left.height - (successor.right.height if successor.right is not None else -1)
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
        if self.maxNode == node:
            if self.root is None:
                self.maxNode = None
            else:
                self.maxNode = self.find_max(self.root)

        # Update heights and perform rotations
        return self.update_delete(rebalance_start)

    def update_delete(self, node):
        """Update tree after deletion and perform rotations if needed"""
        rotations = 0

        while node is not None:
            old_height = node.height
            old_bf = node.balance_factor

            # Update height and size safely
            left_height = node.left.height if node.left is not None and node.left.is_real_node() else -1
            right_height = node.right.height if node.right is not None and node.right.is_real_node() else -1
            node.height = max(left_height, right_height) + 1

            left_size = node.left.size if node.left is not None and node.left.is_real_node() else 0
            right_size = node.right.size if node.right is not None and node.right.is_real_node() else 0
            node.size = left_size + right_size + 1

            # Calculate new balance factor
            new_bf = left_height - right_height

            # Update zero_bf_count if balance factor changes to/from 0
            if old_bf == 0 and new_bf != 0:
                self.zero_bf_count -= 1
            elif old_bf != 0 and new_bf == 0:
                self.zero_bf_count += 1

            node.balance_factor = new_bf

            # Check balance factor for rotation
            if abs(new_bf) == 2:
                rotations += self.rotate(node, new_bf)

            # If height hasn't changed, we can stop updating upwards
            if node.height == old_height:
                break

            node = node.parent

        return rotations

    def find_min(self, node):
        """Find node with minimum key in subtree"""
        if node is None:
            return None

        current = node
        while current.left is not None and current.left.is_real_node():
            current = current.left
        return current

    def find_max(self, node):
        """Find node with maximum key in subtree"""
        if node is None:
            return None

        current = node
        while current.right is not None and current.right.is_real_node():
            current = current.right
        return current

    """returns an array representing dictionary 
    
    @rtype: list
    @returns: a sorted list according to key of tuples (key, value) representing the data structure
    """

    def avl_to_array(self):
        if self.root is None:
            return []
        return self.avl_to_array_rec(self.root, [])

    def avl_to_array_rec(self, node, arr):
        if node is not None and node.is_real_node():
            self.avl_to_array_rec(node.left, arr)
            arr.append((node.key, node.value))
            self.avl_to_array_rec(node.right, arr)
        return arr

    """returns the number of items in dictionary 
    
    @rtype: int
    @returns: the number of items in dictionary 
    """

    def size(self):
        return self.total_nodes

    """returns the root of the tree representing the dictionary
    
    @rtype: AVLNode
    @returns: the root, None if the dictionary is empty
    """

    def get_root(self):
        return self.root

    """gets amir's suggestion of balance factor
    
    @returns: the number of nodes which have balance factor equals to 0 divided by the total number of nodes
    """

    def get_amir_balance_factor(self):
        if self.total_nodes == 0:
            return 0
        return self.zero_bf_count / self.total_nodes
