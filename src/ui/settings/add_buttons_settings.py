from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QCheckBox, QHBoxLayout, QSpinBox, QLabel, QDoubleSpinBox, QListWidget, QFileDialog, QListWidgetItem, QLineEdit, QDialogButtonBox, QDialog, QApplication, QSpacerItem,QSizePolicy
from PySide6.QtCore import Qt, Signal, QMimeData
from PySide6.QtGui import QFont, QDrag
import json


# Define a custom MIME type
BUTTON_LIST_MIME_TYPE = "application/x-buttonlist-items"

class DraggableListWidget(QListWidget):
    # Signal to notify when items have been dropped
    # It will pass the list of dropped data and the target row index
    itemsDropped = Signal(list, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDragDropMode(QListWidget.DragDrop)
        self.setDefaultDropAction(Qt.MoveAction) # Indicate moves are intended
        self.setSelectionMode(QListWidget.SingleSelection)
        self.setAcceptDrops(True)

    def startDrag(self, supportedActions):
        """
        Overrides the default drag initiation.
        Collects the selected item and any subsequent indented items if applicable.
        """
        selected_items = self.selectedItems()
        if not selected_items:
            return

        # We assume single selection for this logic
        start_item = selected_items[0]
        start_row = self.row(start_item)
        start_indent = start_item.data(Qt.UserRole + 1)
        start_action = start_item.data(Qt.UserRole)

        # List to hold data of all items being dragged
        drag_data_list = []

        # Add the primary item being dragged
        item_widget = self.itemWidget(start_item)
        label_text = item_widget.findChild(QLabel).text() if item_widget else start_item.text()
        drag_data_list.append({
            "text": label_text,
            "action": start_action,
            "indent": start_indent,
            "original_row": start_row # Store original row
        })

        # Check if the action is a list (submenu) and if we need to drag children
        if isinstance(start_action, list):
            # Iterate through subsequent items
            for i in range(start_row + 1, self.count()):
                current_item = self.item(i)
                current_indent = current_item.data(Qt.UserRole + 1)

                # If the indent is greater, drag this item too
                if current_indent > start_indent:
                    current_action = current_item.data(Qt.UserRole)
                    current_widget = self.itemWidget(current_item)
                    current_label_text = current_widget.findChild(QLabel).text() if current_widget else current_item.text()
                    drag_data_list.append({
                        "text": current_label_text,
                        "action": current_action,
                        "indent": current_indent,
                        "original_row": i # Store original row
                    })
                else:
                    # Stop when indent is less than or equal
                    break

        # Prepare MIME data
        mime_data = QMimeData()
        # Use json to serialize the list of dictionaries
        encoded_data = json.dumps(drag_data_list).encode('utf-8')
        mime_data.setData(BUTTON_LIST_MIME_TYPE, encoded_data)

        # Create and execute the drag operation
        drag = QDrag(self)
        drag.setMimeData(mime_data)

        # Optional: Set a pixmap for the drag cursor
        # pixmap = start_item.listWidget().viewport().grab(start_item.visualRect())
        # drag.setPixmap(pixmap)
        # drag.setHotSpot(QPoint(pixmap.width() // 2, pixmap.height() // 2))

        # Execute the drag
        result = drag.exec_(supportedActions, Qt.MoveAction)

        # Important: If the drop was internal (Qt.MoveAction), QListWidget might
        # have already removed the item. We need to handle this carefully.
        # For now, we'll let the dropEvent handle insertion and rely on the
        # main widget to reconstruct the list entirely.

    def dragEnterEvent(self, event):
        """Accept drags if they contain our custom MIME type."""
        if event.mimeData().hasFormat(BUTTON_LIST_MIME_TYPE):
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event) # Or event.ignore()

    def dragMoveEvent(self, event):
        """Accept moves if they contain our custom MIME type."""
        if event.mimeData().hasFormat(BUTTON_LIST_MIME_TYPE):
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event) # Or event.ignore()

    def dropEvent(self, event):
        """Handles the drop event."""
        if event.mimeData().hasFormat(BUTTON_LIST_MIME_TYPE):
            event.acceptProposedAction()

            # Decode the data
            encoded_data = event.mimeData().data(BUTTON_LIST_MIME_TYPE)
            drag_data_list = json.loads(encoded_data.data().decode('utf-8'))

            # Determine the drop row
            drop_indicator_item = self.itemAt(event.position().toPoint())
            if drop_indicator_item:
                drop_row = self.row(drop_indicator_item)
                # Logic to decide if dropping *on* or *before* the item
                # This depends on QListWidget's drop indicator behavior
                # For simplicity, let's aim to insert *before* the item at the drop position
            else:
                 # Dropping in empty space at the end
                drop_row = self.count()

            # --- Important Modification ---
            # Instead of modifying the list directly here, we emit a signal
            # to let the parent widget handle the data update and list refresh.
            # This keeps the data logic centralized in ButtonSettings.

            # Extract original rows to identify items potentially moved by Qt's default handling
            original_rows = sorted([item_data["original_row"] for item_data in drag_data_list], reverse=True)

            # Remove the original items *visually* first if InternalMove might have moved them.
            # This is tricky because InternalMove might have already deleted them.
            # A safer approach is often to *not* use InternalMove and handle
            # removal/insertion entirely based on our custom signal.
            # Let's switch DragDropMode for more control:
            # self.setDragDropMode(QListWidget.DragDrop) # Do this in __init__

            # If using DragDrop mode instead of InternalMove:
            # 1. Remove original items (use original_rows, iterate backwards)
            # for row_index in original_rows:
            #    self.takeItem(row_index) # This removes visually

            # 2. Emit the signal with the data and target drop row
            self.itemsDropped.emit(drag_data_list, drop_row)

        else:
            super().dropEvent(event) # Fallback to default if needed

class AddButtonSettings(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent

        self.default_wave = (0.15, 0.75, 0.15, 75) #stength, amp, freq, update freq
        self.wave_switch = True

        self.buttons = []

        self.load_settings() # Load and convert settings

        self.initUI()

    def initUI(self):
        layout = QVBoxLayout()

        self.wave_switch_check = QCheckBox("Toggle Wave Animation")
        self.wave_switch_check.setFont(QFont("Arial", 14))  # Set font size to 14
        self.wave_switch_check.setChecked(self.wave_switch)
        self.wave_switch_check.stateChanged.connect(self.toggle_wave_switch)
        layout.addWidget(self.wave_switch_check)

        self.variation_label = QLabel("Set Wave settings (strength, amplitude, frequency, update frequency ms)", self)
        layout.addWidget(self.variation_label)

        wave_settings_layout = QHBoxLayout()
        self.wave_strength_input = QDoubleSpinBox(self)
        self.wave_strength_input.setRange(0.00, 10.00)
        self.wave_strength_input.setDecimals(2)
        self.wave_strength_input.setSingleStep(0.01)
        self.wave_strength_input.setValue(self.default_wave[0])
        wave_settings_layout.addWidget(self.wave_strength_input)

        self.wave_amplitude_input = QDoubleSpinBox(self)
        self.wave_amplitude_input.setRange(0.00, 10.00)
        self.wave_amplitude_input.setDecimals(2)
        self.wave_amplitude_input.setSingleStep(0.01)
        self.wave_amplitude_input.setValue(self.default_wave[1])
        wave_settings_layout.addWidget(self.wave_amplitude_input)

        self.wave_frequency_input = QDoubleSpinBox(self)
        self.wave_frequency_input.setRange(0.00, 10.00)
        self.wave_frequency_input.setDecimals(2)
        self.wave_frequency_input.setSingleStep(0.01)
        self.wave_frequency_input.setValue(self.default_wave[2])
        wave_settings_layout.addWidget(self.wave_frequency_input)

        self.wave_update_frequency_input = QSpinBox(self)
        self.wave_update_frequency_input.setRange(0, 1000)
        self.wave_update_frequency_input.setValue(self.default_wave[3])
        wave_settings_layout.addWidget(self.wave_update_frequency_input)

        layout.addLayout(wave_settings_layout)

        # Button List Preview
        self.button_list = DraggableListWidget(self)
        #self.button_list.setDragDropMode(QListWidget.InternalMove)
        self.button_list.itemsDropped.connect(self.handle_items_dropped)
        self.refresh_button_list()
        layout.addWidget(self.button_list)
        
        # Add Button
        add_button = QPushButton("Add Button")
        add_button.clicked.connect(self.add_button)
        layout.addWidget(add_button)

        self.apply_button = self.parent.create_custom_button("Apply")
        self.apply_button.clicked.connect(self.apply_settings)
        layout.addWidget(self.apply_button)

        self.reset_button = self.parent.create_custom_button("Reset to Default")
        self.reset_button.clicked.connect(self.reset_settings)
        layout.addWidget(self.reset_button)

        back_button = self.parent.create_custom_button("Back")
        back_button.clicked.connect(lambda: self.parent.stack.setCurrentWidget(self.parent.main_page))
        layout.addWidget(back_button)

        self.setLayout(layout)

    def toggle_wave_switch(self, state):
        self.wave_switch = bool(state)
    
    def add_button(self, parent_action = None):
        
        self.buttons = self.get_button_data()
        # Step 1: Create a custom dialog for button name and submenu option
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Button")

        dialog_layout = QVBoxLayout(dialog)
        name_label = QLabel("Enter the name for the button:")
        name_input = QLineEdit()
        submenu_checkbox = QCheckBox("Open Submenu")
        submenu_checkbox.setChecked(False)
        dialog_buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)

        dialog_layout.addWidget(name_label)
        dialog_layout.addWidget(name_input)
        dialog_layout.addWidget(submenu_checkbox)
        dialog_layout.addWidget(dialog_buttons)

        dialog_buttons.accepted.connect(dialog.accept)
        dialog_buttons.rejected.connect(dialog.reject)

        if dialog.exec() != QDialog.Accepted:
            return  # Exit if canceled

        name = name_input.text().strip()
        if not name:
            return  # Exit if name is empty

        # Step 3: Ask user for file path if not opening a submenu
        if not submenu_checkbox.isChecked():
            file_path, ok = QFileDialog.getOpenFileName(self, "Select a File")
            if not ok or not file_path:
                return  # Exit if canceled
        else:
            file_path = None  # No file path needed for submenu

        # Step 4: Create a new list item with name and file path or submenu action
        if submenu_checkbox.isChecked():
            action = []
        else:
            action = file_path

        if isinstance(parent_action, list):
            # Add the new button to the parent submenu's action list
            parent_list = self.find_parent_list(self.buttons, parent_action)
            if parent_list is not None:
                parent_list.append((name, action))
            #else:
                #print("Error: Could not find parent list!")
        else:
            # Add the new button to the main button list
            self.buttons.append((name, action))

        """item = QListWidgetItem(name)
        item.setData(Qt.UserRole, action)  # Store the action
        self.button_list.addItem(item)"""
        #self.add_button_to_list(name, action)
        #print(self.buttons)
        #print(self.get_button_data())
        self.refresh_button_list()
    
    def find_parent_list(self, button_list, parent_action):
        for button in button_list:
            name, action = button
            if isinstance(action, list) and action == parent_action:
                return action
            if isinstance(action, list):
                result = self.find_parent_list(action, parent_action)
                if result is not None:
                    return result
        return None
        
    def remove_button(self, item):
        row = self.button_list.row(item)
        self.button_list.takeItem(row)
        
    def refresh_button_list(self):
        self.button_list.clear()  # Clear the QListWidget
        if self.get_button_data():
            self.buttons = self.get_button_data()
        for button in self.buttons:
            if len(button) == 3:
                name, action, indent_level = button  # Retrieve the indent level if stored
            else:
                name, action = button
                indent_level = 0  # Default to 0 if no indent level is stored
            self.add_button_to_list(name, action, indent_level)

    def add_button_to_list(self, name, action, indent_level = 0):
        item_widget = QWidget()
        item_layout = QHBoxLayout()

        label = QLabel(name)
        label.setIndent(indent_level * 20)  # Indent based on the level
        delete_button = QPushButton("X")
        delete_button.setFixedSize(20, 20)

        # Add left and right buttons for indentation control
        left_button = QPushButton("<")
        left_button.setFixedSize(20, 20)
        right_button = QPushButton(">")
        right_button.setFixedSize(20, 20)

        item = QListWidgetItem(self.button_list)
        item.setSizeHint(item_widget.sizeHint())

        # Store the action in the item
        item.setData(Qt.UserRole, action)  # This ensures the action is saved properly
        item.setData(Qt.UserRole + 1, indent_level)  # This ensures the indent level is saved properly

        # Connect button clicks to adjust indent level
        left_button.clicked.connect(lambda _, i=item, l=-1: self.change_indent(i, l))
        right_button.clicked.connect(lambda _, i=item, l=1: self.change_indent(i, l))
        delete_button.clicked.connect(lambda _, i=item: self.remove_button(i))

        item_layout.addWidget(label)
        
        # Add a plus button if the action is to open a submenu
        if isinstance(action, list):
            plus_button = QPushButton("+")
            plus_button.setFixedSize(20, 20)
            plus_button.clicked.connect(lambda: self.add_button(action))
            item_layout.addWidget(plus_button)

            # Add sub-buttons with increased indentation
            for sub_name, sub_action in action:
                self.add_button_to_list(sub_name, sub_action, indent_level + 1)

        item_layout.addWidget(left_button)
        item_layout.addWidget(right_button)
        if name not in ["Settings", "Exit"]:
            item_layout.addWidget(delete_button)
        else:
                # Add a spacer item in place of the delete button for alignment
            empty_spacer = QSpacerItem(26, 26, QSizePolicy.Fixed, QSizePolicy.Fixed)
            item_layout.addItem(empty_spacer)

        item_layout.setContentsMargins(0, 0, 0, 0)

        item_widget.setLayout(item_layout)

        self.button_list.setItemWidget(item, item_widget)
    
    def change_indent(self, item, direction):
        # Get the current row of the item
        row = self.button_list.row(item)
        if row < 0 or row >= self.button_list.count():
            #print(f"Error: Row {row} is out of range for self.button_list.")
            return  # Exit if the row is invalid

        # Get the current indent level of the specific item
        indent_level = item.data(Qt.UserRole + 1)
        new_indent = max(0, indent_level + direction)  # Ensure no indent below 0

        # Update the indent level for this specific item
        item.setData(Qt.UserRole + 1, new_indent)

        # Immediately update the item display
        item_widget = self.button_list.itemWidget(item)
        if item_widget:
            label = item_widget.findChild(QLabel)
            if label:
                label.setIndent(new_indent * 20)  # Adjust the indent of the label based on the new indent level
        
        for i in range(row + 1, self.button_list.count()):
            next_item = self.button_list.item(i)
            next_indent = next_item.data(Qt.UserRole + 1)

            # Stop when reaching a button with equal or less indent
            if next_indent <= indent_level:
                break

            min_indent = new_indent + 1
            new_next_indent = max(min_indent, next_indent + direction)
            
            # change indent
            next_item.setData(Qt.UserRole + 1, new_next_indent)
            
            # Update display
            next_widget = self.button_list.itemWidget(next_item)
            if next_widget:
                next_label = next_widget.findChild(QLabel)
                if next_label:
                    next_label.setIndent(new_next_indent * 20)
    
    def handle_items_dropped(self, dropped_data, target_row):
        """
        Slot to handle the drop event signal from DraggableListWidget.
        Updates the self.buttons data structure and refreshes the list.
        """
        #print(f"Items dropped. Target row: {target_row}")
        #print(f"Dropped data (potentially modified): {dropped_data}")

        if not dropped_data:
            return

        # --- Retrieve Original Items (Robustly) ---
        # Map original_row -> (name, action) tuple from the CURRENT self.buttons
        original_items_mapping = {}
        current_row = 0
        def find_original_items_recursive(button_list):
            nonlocal current_row
            for i in range(len(button_list)):
                name, action = button_list[i]
                original_items_mapping[current_row] = (name, action)
                current_row += 1
                if isinstance(action, list):
                    find_original_items_recursive(action)

        find_original_items_recursive(self.buttons) # Populate the mapping

        # Map the serializable dropped_data back to original tuples using the mapping
        items_to_move_original = []
        for data in dropped_data:
            original_row = data.get("original_row", -1)
            original_tuple = original_items_mapping.get(original_row)
            if original_tuple:
                items_to_move_original.append(original_tuple)
            else:
                #print(f"Warning: Could not find original item tuple for row {original_row}")
                # Fallback using potentially incomplete data from drop
                # This might cause removal to fail if action was non-serializable
                action_data = data['action']
                # Attempt to reconstruct list if needed? Risky.
                # Best effort:
                if isinstance(action_data, str) and action_data.startswith("NON_SERIALIZABLE_TYPE:"):
                     # Cannot reliably reconstruct original action here
                     # Removal based on this fallback tuple will likely fail comparison
                     #print(f"  -> Using placeholder action for {data['text']}")
                     pass # Or use a specific placeholder object if needed downstream

                items_to_move_original.append((data['text'], action_data))

        #print(f"Attempting to move/remove these original items: {items_to_move_original}")


        # 1. Reconstruct the nested structure that was dragged (using original tuples)
        #    Focus on the top-level item(s) in the drag operation.
        dragged_structure_alt = []
        if items_to_move_original:
            first_item_original_tuple = items_to_move_original[0]
            # Append the first item tuple. If it was a parent with children,
            # the children are already correctly inside its 'action' list.
            dragged_structure_alt.append(first_item_original_tuple)

        #print(f"Reconstructed dragged structure to insert: {dragged_structure_alt}")


        # 2. Remove original items from self.buttons using ROBUST comparison
        items_to_remove_copy = list(items_to_move_original) # Use original tuples for removal search

        def remove_items_recursive(button_list, items_to_remove):
            # items_to_remove is a list of tuples (name, action) that need to be removed
            items_kept = []
            removed_count = 0
            # Iterate through a copy of indices for safe removal
            for i in range(len(button_list) - 1, -1, -1): # Iterate backwards
                name, action = button_list[i]
                current_item_tuple = (name, action) # The actual tuple in the current list

                found_in_remove_list = False
                rem_idx_to_pop = -1 # Index in items_to_remove list to pop if match found

                for rem_idx, rem_tuple in enumerate(items_to_remove):
                    rem_name, rem_action = rem_tuple # Tuple from the list of items we want to remove

                    # ***** Robust Comparison Logic *****
                    # 1. Compare by name
                    if name == rem_name:
                        # 2. Compare action type (important for list vs non-list)
                        if type(action) == type(rem_action):
                            # 3. Optional: If both are lists, maybe compare length?
                            # if isinstance(action, list) and len(action) != len(rem_action):
                            #     continue # Definitely not the same if lengths differ

                            # If name and action type match, consider it the item to remove.
                            # This assumes names are unique enough within their context.
                            # If names aren't unique, you'd need a more complex ID system.
                            found_in_remove_list = True
                            rem_idx_to_pop = rem_idx
                            break # Found match for current_item_tuple
                    # ***** End Comparison *****

                if found_in_remove_list:
                    #print(f"  -> Removing item: Name='{name}', Type(Action)={type(action)}")
                    del button_list[i] # Remove from the actual list being iterated
                    items_to_remove.pop(rem_idx_to_pop) # Remove from the search list
                    removed_count += 1
                elif isinstance(action, list):
                    # Item wasn't removed, if it's a list, recurse into it
                    sub_removed_count = remove_items_recursive(action, items_to_remove)
                    removed_count += sub_removed_count

            return removed_count

        # Perform removal on self.buttons
        #print("Starting removal process...")
        total_removed = remove_items_recursive(self.buttons, items_to_remove_copy)
        #print(f"Finished removal process. Items removed: {total_removed}")
        #print(f"Buttons state after removal: {self.buttons}") # Check the state!

        # Ensure all items intended for removal were actually removed
        #if items_to_remove_copy:
             #print(f"Warning: Failed to remove some items: {items_to_remove_copy}")


        # 3. Find insertion point in the *modified* self.buttons structure
        # (Keep the existing find_insertion_point and count_visual_rows_recursive functions)
        def find_insertion_point(button_list, current_row_index_ref, target_row):
            """
            Finds the target list and index for insertion, prioritizing deeper lists.
            current_row_index_ref is a list containing the current visual row [0].
            target_row is the desired visual row for insertion.
            """
            # Keep track of the starting row index when entering this level of recursion
            entry_row_index = current_row_index_ref[0]

            for i in range(len(button_list)):
                name, action = button_list[i]
                current_item_visual_row = entry_row_index + i # The visual row of button_list[i] itself

                is_sublist = isinstance(action, list)
                sublist_rows = 0
                if is_sublist:
                    sublist_rows = count_visual_rows_recursive(action) # Count rows ONLY in the sublist

                total_rows_for_item_and_children = 1 + sublist_rows

                # --- Decision Logic ---

                # Case 1: Target row matches the row of this item EXACTLY.
                if current_row_index_ref[0] == target_row:
                    if is_sublist:
                        # If it's a sublist, PRIORITIZE inserting at the beginning of the sublist.
                        #print(f"  Target matches parent '{name}' (Row {target_row}). Prioritizing insert into its sublist at index 0.")
                        # Advance global row counter past the parent item itself before returning sublist
                        current_row_index_ref[0] += 1
                        return action, 0 # Return the sublist (action) and index 0
                    else:
                        # It's a simple item, insert BEFORE it in the current list.
                        #print(f"  Target matches simple item '{name}' (Row {target_row}). Inserting before it at index {i}.")
                        return button_list, i

                # Case 2: Target row is BEYOND the current item's row, but potentially within its children.
                elif is_sublist and target_row > current_row_index_ref[0] and target_row < current_row_index_ref[0] + total_rows_for_item_and_children:
                    # Target row falls within the visual space occupied by the children. Recurse.
                    #print(f"  Target row {target_row} is within children of '{name}'. Recursing.")
                    # Advance global row counter past the parent item itself before recursing
                    current_row_index_ref[0] += 1
                    found_list, found_index = find_insertion_point(action, current_row_index_ref, target_row)
                    if found_list is not None:
                        return found_list, found_index
                    else:
                        # Fallback if recursion fails (e.g., target somehow invalid within sub-range)
                        # Inserting at the end of the sublist might be a reasonable fallback.
                        #print(f"  WARN: Recursion did not find exact spot in '{name}' for target {target_row}. Inserting at end of sublist.")
                        # We need to ensure the global counter reflects rows consumed by recursion failure? Tricky.
                        # Let's return the end of the sublist for now.
                        return action, len(action) # Insert at end of the sublist

                # --- Advance counter past the current item and its children ---
                current_row_index_ref[0] += total_rows_for_item_and_children


            # If loop finishes, the target_row is after all items processed at this level.
            # This check ensures we handle dropping at the very end.
            # Note: current_row_index_ref[0] now reflects the row number AFTER the last item of this list.
            if target_row >= current_row_index_ref[0]:
                #print(f"  Target row {target_row} is after all items in this list. Inserting at end (index {len(button_list)}).")
                return button_list, len(button_list)

            # Should ideally not be reached if target_row is valid and logic is correct
            #print(f"  WARN: find_insertion_point reached unexpected state. Target: {target_row}, Current Index: {current_row_index_ref[0]}")
            return None, -1 # Indicate failure


        # Make sure count_visual_rows_recursive is defined within ButtonSettings or accessible
        def count_visual_rows_recursive(button_list):
                count = 0
                for _, action in button_list:
                    count += 1 # Count the item itself
                    if isinstance(action, list):
                        count += count_visual_rows_recursive(action) # Add count of sub-items
                return count

        # Ensure the call to find_insertion_point uses a list for the mutable index
        insertion_list, insertion_index = find_insertion_point(self.buttons, [0], target_row) # Pass [0]



        # 4. Insert the reconstructed dragged structure
        if insertion_list is not None:
             #print(f"Inserting at index {insertion_index} in list: {'Top Level' if insertion_list is self.buttons else 'Sublist'}")
             # Insert the structure (using the alt structure which just has top-level dragged items)
             for item_tuple in reversed(dragged_structure_alt): # Insert in reverse to maintain order relative to each other
                  insertion_list.insert(insertion_index, item_tuple)
             #print(f"Buttons after insertion: {self.buttons}")
        else:
             # This case might happen if target_row becomes invalid after removals.
             # Safest fallback might be to append to the top level.
             #print(f"Error: Could not find insertion point for target_row {target_row}. Appending to top level.")
             for item_tuple in dragged_structure_alt:
                  self.buttons.append(item_tuple)


        # 5. Refresh the visual list from the updated self.buttons
        #print("Refreshing button list view...")
        self.refresh_button_list()

 
    def get_button_data(self):
        button_data = []
        stack = []

        for i in range(self.button_list.count()):
            item = self.button_list.item(i)
            item_widget = self.button_list.itemWidget(item)
            
            if item_widget:
                label = item_widget.findChild(QLabel)
                if label:
                    action = item.data(Qt.UserRole)
                    indent_level = item.data(Qt.UserRole + 1)

                    # Pop items from the stack if indent decreases
                    while stack and stack[-1]["indent"] >= indent_level:
                        stack.pop()

                    new_entry = (label.text(), [] if isinstance(action, list) else action)

                    if stack:
                        # Add to the current level's list
                        parent_action = stack[-1]["data"][-1][1]  # Access parent list
                        parent_action.append(new_entry)
                    else:
                        # Top-level button
                        button_data.append(new_entry)

                    # Push to stack if it's a list (submenu)
                    if isinstance(action, list):
                        stack.append({"data": button_data if not stack else parent_action, "indent": indent_level})

        return button_data

    def apply_settings(self):
        wave_settings = {
            "strength":  self.wave_strength_input.value(),
            "amplitude": self.wave_amplitude_input.value(),
            "frequency": self.wave_frequency_input.value(),
            "update_frequency": self.wave_update_frequency_input.value()
        }

        #print()
        #print("heres button data:", self.get_button_data())
        #print("button list", self.buttons)

        button_data = self.get_button_data()
        self.buttons = button_data
        self.parent.save_setting("buttons", button_data)

        # Update the GameMenu with the new button data
        self.parent.parent.update_game_menu_buttons(button_data)

        #print(wave_settings)
        return

    def reset_settings(self):
        self.buttons = [
                ("Settings", None),
                ("Exit", None),
            ]
        
        self.refresh_button_list()
        self.parent.parent.update_game_menu_buttons(self.buttons)
        self.parent.save_setting("buttons", self.buttons)
        return
    
    def load_settings(self):
        """Loads button settings from the parent and converts lists back to tuples."""
        settings = self.parent.load_settings() # Load raw settings from parent
        # Get the raw 'buttons' data, which might contain lists instead of tuples
        raw_buttons_data = settings.get("buttons", []) # Default to empty list

        if raw_buttons_data:
            # Convert the loaded list structure back into the tuple structure
            self.buttons = self._convert_to_tuples_recursive(raw_buttons_data)
            #print("Converted loaded buttons back to tuple structure:")
            #print(self.buttons)
        else:
            # Keep the default if nothing was loaded
            #print("No button data found in settings, using default.")
            # Ensure default self.buttons use lambdas/functions correctly
            self.buttons = [
                ("Settings", None),
                ("Exit", None),
            ]

        self.parent.parent.update_game_menu_buttons(self.buttons)
        
    
    def _convert_to_tuples_recursive(self, data):
        """
        Recursively converts lists representing button entries back to tuples
        after loading from JSON.
        Submenu lists remain lists.
        """
        if isinstance(data, list):
            # Check if it looks like a button entry: typically [name, action]
            # Be careful not to convert submenu lists themselves into tuples.
            # A simple heuristic: Is it a list of length 2? More robust checks possible.
            if len(data) == 2 and not isinstance(data[0], list): # Assume name isn't a list
                # It's likely a button entry [name, action]. Convert the action recursively first.
                name = data[0]
                action = self._convert_to_tuples_recursive(data[1]) # Recurse on action
                return (name, action) # Return as a tuple
            else:
                # It's likely a list of button entries (a submenu or the top-level list).
                # Return a new list with each element converted recursively.
                return [self._convert_to_tuples_recursive(item) for item in data]
        # If it's not a list (e.g., str, dict, int), return it unchanged
        return data