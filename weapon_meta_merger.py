#!/usr/bin/env python3
"""
FiveM Weapon Meta Files Merger
Automatically merges weapon meta files from multiple folders into one combined folder.
"""

import os
import sys
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import List, Dict, Set
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

# Windows-specific imports for multi-folder selection
if sys.platform == 'win32':
    try:
        from ctypes import windll, c_wchar_p, c_uint, c_void_p, POINTER, Structure, byref
        from ctypes.wintypes import HWND, LPWSTR, LPCWSTR, BOOL, DWORD
        import pythoncom
        HAS_WIN32_MULTISELECT = True
    except ImportError:
        HAS_WIN32_MULTISELECT = False
else:
    HAS_WIN32_MULTISELECT = False


class WeaponMetaMerger:
    """Handles merging of weapon meta files from multiple folders."""

    def __init__(self):
        self.weapon_names: Set[str] = set()
        self.source_folders: List[Path] = []
        self.log_callback = None  # Store log callback for use in methods

    def extract_weapon_names_from_folder(self, folder: Path) -> List[str]:
        """Extract weapon names from weapons.meta or other meta files."""
        weapons = []
        weapons_meta = folder / "weapons.meta"

        if weapons_meta.exists():
            try:
                # Fix broken XML encoding declaration before parsing
                content = weapons_meta.read_text(encoding='utf-8', errors='ignore')
                content = content.replace('encoding="UTF - 8"', 'encoding="UTF-8"')
                content = content.replace("encoding='UTF - 8'", "encoding='UTF-8'")
                root = ET.fromstring(content)

                # Find all weapon names in <Name> tags within CWeaponInfo items
                for item in root.findall(".//Item[@type='CWeaponInfo']"):
                    name_elem = item.find("Name")
                    if name_elem is not None and name_elem.text:
                        weapons.append(name_elem.text)
            except Exception as e:
                print(f"Error parsing weapons.meta in {folder}: {e}")

        return weapons

    def merge_contentunlocks(self, folders: List[Path], output_folder: Path) -> None:
        """Merge contentunlocks.meta files."""
        all_unlocks = []

        for folder in folders:
            meta_file = folder / "contentunlocks.meta"
            if not meta_file.exists():
                print(f"  [SKIP] contentunlocks.meta not found in {folder.name}")
                continue

            try:
                # Fix broken XML encoding declaration before parsing
                content = meta_file.read_text(encoding='utf-8', errors='ignore')
                content = content.replace('encoding="UTF - 8"', 'encoding="UTF-8"')
                content = content.replace("encoding='UTF - 8'", "encoding='UTF-8'")
                root = ET.fromstring(content)

                for item in root.findall(".//listOfUnlocks/Item"):
                    if item.text and item.text not in all_unlocks:
                        all_unlocks.append(item.text)
                print(f"  [OK] Found {len(all_unlocks)} unlocks in {folder.name}")
            except Exception as e:
                print(f"  [ERROR] parsing contentunlocks.meta in {folder}: {e}")

        # Create merged file
        if all_unlocks:
            print(f"  [WRITE] Creating contentunlocks.meta with {len(all_unlocks)} items")
            root = ET.Element("SContentUnlocks")
            list_elem = ET.SubElement(root, "listOfUnlocks")
            for unlock in all_unlocks:
                item = ET.SubElement(list_elem, "Item")
                item.text = unlock

            self._write_xml(root, output_folder / "contentunlocks.meta")

    def merge_loadouts(self, folders: List[Path], output_folder: Path) -> None:
        """Merge loadouts.meta files."""
        all_weapons = []

        for folder in folders:
            meta_file = folder / "loadouts.meta"
            if not meta_file.exists():
                continue

            try:
                # Fix broken XML encoding declaration before parsing
                content = meta_file.read_text(encoding='utf-8', errors='ignore')
                content = content.replace('encoding="UTF - 8"', 'encoding="UTF-8"')
                content = content.replace("encoding='UTF - 8'", "encoding='UTF-8'")
                root = ET.fromstring(content)

                # Get weapons from first loadout
                for item in root.findall(".//LoadOuts/Item[1]/Items/Item[@type='CLoadOutWeapon']"):
                    weapon_name_elem = item.find("WeaponName")
                    if weapon_name_elem is not None and weapon_name_elem.text:
                        weapon_name = weapon_name_elem.text
                        if weapon_name not in [w.find("WeaponName").text for w in all_weapons]:
                            all_weapons.append(item)
            except Exception as e:
                print(f"Error parsing loadouts.meta in {folder}: {e}")

        # Create merged file
        if all_weapons:
            root = ET.Element("CPedInventoryLoadOutManager")
            loadouts = ET.SubElement(root, "LoadOuts")

            # Create two loadout entries (LOADOUT_CHEAT_0 and LOADOUT_CHEAT_1)
            for i in range(2):
                loadout_item = ET.SubElement(loadouts, "Item")
                name_elem = ET.SubElement(loadout_item, "Name")
                name_elem.text = f"LOADOUT_CHEAT_{i}"
                items_elem = ET.SubElement(loadout_item, "Items")

                for weapon in all_weapons:
                    # Deep copy the weapon item
                    new_weapon = ET.SubElement(items_elem, "Item", type="CLoadOutWeapon")
                    for child in weapon:
                        new_child = ET.SubElement(new_weapon, child.tag)
                        new_child.text = child.text
                        new_child.attrib.update(child.attrib)

            self._write_xml(root, output_folder / "loadouts.meta")

    def merge_weaponarchetypes(self, folders: List[Path], output_folder: Path) -> None:
        """Merge weaponarchetypes.meta files."""
        all_models = []
        seen_models = set()

        for folder in folders:
            meta_file = folder / "weaponarchetypes.meta"
            if not meta_file.exists():
                if self.log_callback:
                    self.log_callback(f"  [SKIP] weaponarchetypes.meta not found in {folder.name}\n")
                continue

            try:
                # Fix broken XML encoding declaration before parsing
                content = meta_file.read_text(encoding='utf-8', errors='ignore')
                # Fix "UTF - 8" to "UTF-8"
                content = content.replace('encoding="UTF - 8"', 'encoding="UTF-8"')
                content = content.replace("encoding='UTF - 8'", "encoding='UTF-8'")

                # Parse the fixed content
                root = ET.fromstring(content)

                models_found = 0
                for item in root.findall(".//InitDatas/Item"):
                    model_name_elem = item.find("modelName")
                    if model_name_elem is not None and model_name_elem.text:
                        model_name = model_name_elem.text
                        if model_name not in seen_models:
                            seen_models.add(model_name)
                            all_models.append(item)
                            models_found += 1

                if self.log_callback:
                    self.log_callback(f"  [OK] Found {models_found} models in {folder.name}\n")
            except Exception as e:
                msg = f"Error parsing weaponarchetypes.meta in {folder}: {e}"
                print(msg)
                if self.log_callback:
                    self.log_callback(f"  [ERROR] {msg}\n")

        # Create merged file
        if all_models:
            root = ET.Element("CWeaponModelInfo__InitDataList")
            init_datas = ET.SubElement(root, "InitDatas")

            for model in all_models:
                new_item = ET.SubElement(init_datas, "Item")
                for child in model:
                    new_child = ET.SubElement(new_item, child.tag)
                    new_child.text = child.text
                    for attr, val in child.attrib.items():
                        new_child.set(attr, val)

            self._write_xml(root, output_folder / "weaponarchetypes.meta")

    def merge_weapons(self, folders: List[Path], output_folder: Path) -> None:
        """Merge weapons.meta files - most complex one."""
        all_slot_navigate = []
        all_slot_best = []
        all_weapon_infos = []
        seen_weapons = set()
        order_counter = 88
        best_order_counter = 316

        for folder in folders:
            meta_file = folder / "weapons.meta"
            if not meta_file.exists():
                continue

            try:
                # Fix broken XML encoding declaration before parsing
                content = meta_file.read_text(encoding='utf-8', errors='ignore')
                # Fix "UTF - 8" to "UTF-8"
                content = content.replace('encoding="UTF - 8"', 'encoding="UTF-8"')
                content = content.replace("encoding='UTF - 8'", "encoding='UTF-8'")

                # Parse the fixed content
                root = ET.fromstring(content)

                # Get weapon infos - try multiple paths to find weapons
                # Some mods use Item[1], some use Item[2]
                weapon_items = []
                weapon_items.extend(root.findall(".//Infos/Item[1]/Infos/Item[@type='CWeaponInfo']"))
                weapon_items.extend(root.findall(".//Infos/Item[2]/Infos/Item[@type='CWeaponInfo']"))

                for item in weapon_items:
                    name_elem = item.find("Name")
                    if name_elem is not None and name_elem.text:
                        weapon_name = name_elem.text
                        if weapon_name not in seen_weapons:
                            seen_weapons.add(weapon_name)

                            # Update slot navigate order
                            slot_elem = item.find("Slot")
                            if slot_elem is not None:
                                slot_name = slot_elem.text
                                all_slot_navigate.append((weapon_name, slot_name))
                                all_slot_best.append((weapon_name, slot_name))

                            all_weapon_infos.append(item)

                if self.log_callback:
                    self.log_callback(f"  [OK] Found {len(weapon_items)} weapons in {folder.name}\n")
            except Exception as e:
                msg = f"Error parsing weapons.meta in {folder}: {e}"
                print(msg)
                if self.log_callback:
                    self.log_callback(f"  [ERROR] {msg}\n")

        if not all_weapon_infos:
            return

        # Create merged weapons.meta
        root = ET.Element("CWeaponInfoBlob")

        # SlotNavigateOrder
        slot_nav_order = ET.SubElement(root, "SlotNavigateOrder")
        for idx, (weapon_name, slot_name) in enumerate(all_slot_navigate):
            item = ET.SubElement(slot_nav_order, "Item")
            weapon_slots = ET.SubElement(item, "WeaponSlots")
            slot_item = ET.SubElement(weapon_slots, "Item")
            order_num = ET.SubElement(slot_item, "OrderNumber")
            order_num.set("value", str(88 + idx))
            entry = ET.SubElement(slot_item, "Entry")
            entry.text = slot_name

        # Duplicate SlotNavigateOrder (required by game)
        for idx, (weapon_name, slot_name) in enumerate(all_slot_navigate):
            item = ET.SubElement(slot_nav_order, "Item")
            weapon_slots = ET.SubElement(item, "WeaponSlots")
            slot_item = ET.SubElement(weapon_slots, "Item")
            order_num = ET.SubElement(slot_item, "OrderNumber")
            order_num.set("value", str(88 + idx))
            entry = ET.SubElement(slot_item, "Entry")
            entry.text = slot_name

        # SlotBestOrder
        slot_best_order = ET.SubElement(root, "SlotBestOrder")
        weapon_slots_best = ET.SubElement(slot_best_order, "WeaponSlots")
        for idx, (weapon_name, slot_name) in enumerate(all_slot_best):
            slot_item = ET.SubElement(weapon_slots_best, "Item")
            order_num = ET.SubElement(slot_item, "OrderNumber")
            order_num.set("value", str(316 + idx))
            entry = ET.SubElement(slot_item, "Entry")
            entry.text = slot_name

        # Empty elements
        ET.SubElement(root, "TintSpecValues")
        ET.SubElement(root, "FiringPatternAliases")
        ET.SubElement(root, "UpperBodyFixupExpressionData")
        ET.SubElement(root, "AimingInfos")

        # Infos section
        infos = ET.SubElement(root, "Infos")
        empty_item1 = ET.SubElement(infos, "Item")
        ET.SubElement(empty_item1, "Infos")

        weapon_infos_item = ET.SubElement(infos, "Item")
        weapon_infos_list = ET.SubElement(weapon_infos_item, "Infos")

        for weapon_info in all_weapon_infos:
            self._copy_element(weapon_info, weapon_infos_list)

        empty_item2 = ET.SubElement(infos, "Item")
        ET.SubElement(empty_item2, "Infos")
        empty_item3 = ET.SubElement(infos, "Item")
        ET.SubElement(empty_item3, "Infos")

        ET.SubElement(root, "VehicleWeaponInfos")
        ET.SubElement(root, "WeaponGroupDamageForArmouredVehicleGlass")

        name_elem = ET.SubElement(root, "Name")
        name_elem.text = "DLC - Combined Weapons"

        self._write_xml(root, output_folder / "weapons.meta")

    def merge_pickups(self, folders: List[Path], output_folder: Path) -> None:
        """Merge pickups.meta files."""
        all_pickups = []
        all_rewards = []
        seen_pickups = set()
        seen_rewards = set()

        for folder in folders:
            meta_file = folder / "pickups.meta"
            if not meta_file.exists():
                continue

            try:
                tree = ET.parse(meta_file)
                root = tree.getroot()

                # Get pickups
                for item in root.findall(".//pickupData/Item[@type='CPickupData']"):
                    name_elem = item.find("Name")
                    if name_elem is not None and name_elem.text:
                        pickup_name = name_elem.text
                        if pickup_name not in seen_pickups:
                            seen_pickups.add(pickup_name)
                            all_pickups.append(item)

                # Get rewards
                for item in root.findall(".//rewardData/Item[@type='CPickupRewardWeapon']"):
                    name_elem = item.find("Name")
                    if name_elem is not None and name_elem.text:
                        reward_name = name_elem.text
                        if reward_name not in seen_rewards:
                            seen_rewards.add(reward_name)
                            all_rewards.append(item)
            except Exception as e:
                print(f"Error parsing pickups.meta in {folder}: {e}")

        if not all_pickups:
            return

        # Create merged file
        root = ET.Element("CPickupDataManager")
        pickup_data = ET.SubElement(root, "pickupData")

        for pickup in all_pickups:
            self._copy_element(pickup, pickup_data)

        ET.SubElement(root, "actionData")

        reward_data = ET.SubElement(root, "rewardData")
        for reward in all_rewards:
            self._copy_element(reward, reward_data)

        self._write_xml(root, output_folder / "pickups.meta")

    def merge_pedpersonality(self, folders: List[Path], output_folder: Path) -> None:
        """Merge pedpersonality.meta files."""
        all_weapons = []

        for folder in folders:
            weapons = self.extract_weapon_names_from_folder(folder)
            all_weapons.extend(weapons)

        # Remove duplicates while preserving order
        all_weapons = list(dict.fromkeys(all_weapons))

        if not all_weapons:
            return

        # Use first folder's pedpersonality.meta as template
        template_file = None
        for folder in folders:
            meta_file = folder / "pedpersonality.meta"
            if meta_file.exists():
                template_file = meta_file
                break

        if not template_file:
            return

        try:
            # Fix broken XML encoding declaration before parsing
            content = template_file.read_text(encoding='utf-8', errors='ignore')
            content = content.replace('encoding="UTF - 8"', 'encoding="UTF-8"')
            content = content.replace("encoding='UTF - 8'", "encoding='UTF-8'")
            root = ET.fromstring(content)

            # Update all weapon lists
            for weapons_elem in root.findall(".//Weapons"):
                weapons_elem.clear()
                for weapon_name in all_weapons:
                    item = ET.SubElement(weapons_elem, "Item")
                    item.text = weapon_name

            self._write_xml(root, output_folder / "pedpersonality.meta")
        except Exception as e:
            msg = f"Error creating pedpersonality.meta: {e}"
            print(msg)
            if self.log_callback:
                self.log_callback(f"  [ERROR] {msg}\n")

    def merge_weaponanimations(self, folders: List[Path], output_folder: Path) -> None:
        """Merge weaponanimations.meta files."""
        all_animations = []
        seen_weapons = set()

        for folder in folders:
            meta_file = folder / "weaponanimations.meta"
            if not meta_file.exists():
                continue

            try:
                # Fix broken XML encoding declaration before parsing
                content = meta_file.read_text(encoding='utf-8', errors='ignore')
                content = content.replace('encoding="UTF - 8"', 'encoding="UTF-8"')
                content = content.replace("encoding='UTF - 8'", "encoding='UTF-8'")
                root = ET.fromstring(content)

                for item in root.findall(".//WeaponAnimations/Item"):
                    weapon_key = item.get("key")
                    if weapon_key and weapon_key not in seen_weapons:
                        seen_weapons.add(weapon_key)
                        all_animations.append(item)
            except Exception as e:
                msg = f"Error parsing weaponanimations.meta in {folder}: {e}"
                print(msg)
                if self.log_callback:
                    self.log_callback(f"  [ERROR] {msg}\n")

        if not all_animations:
            return

        # Create merged file
        root = ET.Element("CWeaponAnimationsSets")
        weapon_anim_sets = ET.SubElement(root, "WeaponAnimationsSets")
        default_item = ET.SubElement(weapon_anim_sets, "Item", key="Default")
        weapon_anims = ET.SubElement(default_item, "WeaponAnimations")

        for anim in all_animations:
            self._copy_element(anim, weapon_anims)

        self._write_xml(root, output_folder / "weaponanimations.meta")

    def copy_other_files(self, folders: List[Path], output_folder: Path) -> None:
        """Copy other non-merged files like weaponcomponents.meta, dlctext.meta."""
        files_to_copy = ["weaponcomponents.meta", "dlctext.meta", "fxmanifest.lua", "__resource.lua"]

        for filename in files_to_copy:
            for folder in folders:
                source_file = folder / filename
                if source_file.exists():
                    shutil.copy2(source_file, output_folder / filename)
                    break

    def merge_folders(self, folders: List[Path], output_folder: Path, log_callback=None) -> bool:
        """Main merge function."""
        try:
            self.source_folders = folders
            self.log_callback = log_callback  # Store for use in _write_xml

            # Create output folder
            output_folder.mkdir(parents=True, exist_ok=True)

            if log_callback:
                log_callback(f"Created output folder: {output_folder}\n")
                log_callback(f"Python version: {sys.version}\n\n")

            # Merge each meta file type (SKIP contentunlocks, loadouts, pickups)
            # if log_callback:
            #     log_callback("Merging contentunlocks.meta...\n")
            # try:
            #     self.merge_contentunlocks(folders, output_folder)
            # except Exception as e:
            #     if log_callback:
            #         log_callback(f"ERROR in contentunlocks: {str(e)}\n")

            # if log_callback:
            #     log_callback("Merging loadouts.meta...\n")
            # try:
            #     self.merge_loadouts(folders, output_folder)
            # except Exception as e:
            #     if log_callback:
            #         log_callback(f"ERROR in loadouts: {str(e)}\n")

            if log_callback:
                log_callback("Merging weaponarchetypes.meta...\n")
            try:
                self.merge_weaponarchetypes(folders, output_folder)
            except Exception as e:
                if log_callback:
                    log_callback(f"ERROR in weaponarchetypes: {str(e)}\n")

            if log_callback:
                log_callback("Merging weapons.meta...\n")
            try:
                self.merge_weapons(folders, output_folder)
            except Exception as e:
                if log_callback:
                    log_callback(f"ERROR in weapons: {str(e)}\n")

            # if log_callback:
            #     log_callback("Merging pickups.meta...\n")
            # try:
            #     self.merge_pickups(folders, output_folder)
            # except Exception as e:
            #     if log_callback:
            #         log_callback(f"ERROR in pickups: {str(e)}\n")

            if log_callback:
                log_callback("Merging pedpersonality.meta...\n")
            try:
                self.merge_pedpersonality(folders, output_folder)
            except Exception as e:
                if log_callback:
                    log_callback(f"ERROR in pedpersonality: {str(e)}\n")

            if log_callback:
                log_callback("Merging weaponanimations.meta...\n")
            try:
                self.merge_weaponanimations(folders, output_folder)
            except Exception as e:
                if log_callback:
                    log_callback(f"ERROR in weaponanimations: {str(e)}\n")

            if log_callback:
                log_callback("Copying other files...\n")
            try:
                self.copy_other_files(folders, output_folder)
            except Exception as e:
                if log_callback:
                    log_callback(f"ERROR copying files: {str(e)}\n")

            if log_callback:
                log_callback(f"\n✓ Successfully merged {len(folders)} folders!\n")
                log_callback(f"Output folder: {output_folder}\n")

            return True

        except Exception as e:
            if log_callback:
                log_callback(f"\n✗ Error during merge: {str(e)}\n")
            return False

    def _copy_element(self, source: ET.Element, parent: ET.Element) -> None:
        """Deep copy an XML element to another parent."""
        new_elem = ET.SubElement(parent, source.tag)
        new_elem.text = source.text
        new_elem.tail = source.tail
        new_elem.attrib.update(source.attrib)

        for child in source:
            self._copy_element(child, new_elem)

    def _write_xml(self, root: ET.Element, filepath: Path) -> None:
        """Write XML to file with proper formatting."""
        try:
            # Try to use ET.indent if available (Python 3.9+)
            tree = ET.ElementTree(root)
            if hasattr(ET, 'indent'):
                ET.indent(tree, space="  ")
            else:
                # Fallback for older Python versions
                self._indent_xml(root)

            tree.write(filepath, encoding="UTF-8", xml_declaration=True)
            msg = f"Successfully wrote: {filepath.name}\n"
            print(msg)
            if self.log_callback:
                self.log_callback(f"  ✓ {msg}")
        except Exception as e:
            msg = f"Error writing {filepath}: {e}\n"
            print(msg)
            if self.log_callback:
                self.log_callback(f"  ✗ {msg}")
            raise

    def _indent_xml(self, elem: ET.Element, level: int = 0) -> None:
        """Manually indent XML for older Python versions."""
        i = "\n" + level * "  "
        if len(elem):
            if not elem.text or not elem.text.strip():
                elem.text = i + "  "
            if not elem.tail or not elem.tail.strip():
                elem.tail = i
            for child in elem:
                self._indent_xml(child, level + 1)
            if not child.tail or not child.tail.strip():
                child.tail = i
        else:
            if level and (not elem.tail or not elem.tail.strip()):
                elem.tail = i


class MergerGUI:
    """GUI for the weapon meta merger."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("FiveM Weapon Meta Merger")
        self.root.geometry("900x700")
        self.root.configure(bg="#1e1e1e")

        # Set icon if available
        try:
            self.root.iconbitmap('icon.ico')
        except:
            pass

        self.merger = WeaponMetaMerger()
        self.selected_folders: List[Path] = []

        self.setup_ui()

    def setup_ui(self):
        """Setup the GUI interface."""
        # Main container with padding
        main_container = tk.Frame(self.root, bg="#1e1e1e")
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Header Frame with gradient effect
        header_frame = tk.Frame(main_container, bg="#2d2d30", relief=tk.RAISED, bd=2)
        header_frame.pack(fill=tk.X, pady=(0, 20))

        # Title with icon
        title_container = tk.Frame(header_frame, bg="#2d2d30")
        title_container.pack(pady=15)

        title_label = tk.Label(
            title_container,
            text="⚔️ FiveM Weapon Meta Merger",
            font=("Segoe UI", 20, "bold"),
            bg="#2d2d30",
            fg="#61dafb"
        )
        title_label.pack()

        subtitle_label = tk.Label(
            title_container,
            text="Combine multiple weapon meta files into one seamless package",
            font=("Segoe UI", 10, "italic"),
            bg="#2d2d30",
            fg="#9cdcfe"
        )
        subtitle_label.pack(pady=(5, 0))

        # Control Frame
        control_frame = tk.Frame(main_container, bg="#1e1e1e")
        control_frame.pack(fill=tk.X, pady=(0, 15))

        # Modern buttons with hover effect
        button_style = {
            "font": ("Segoe UI", 11, "bold"),
            "relief": tk.FLAT,
            "cursor": "hand2",
            "padx": 25,
            "pady": 10,
            "borderwidth": 0
        }

        select_btn = tk.Button(
            control_frame,
            text="📁 Select Folders",
            command=self.select_folders,
            bg="#4CAF50",
            fg="white",
            activebackground="#45a049",
            activeforeground="white",
            **button_style
        )
        select_btn.pack(side=tk.LEFT, padx=5)
        self._add_hover_effect(select_btn, "#4CAF50", "#45a049")

        clear_btn = tk.Button(
            control_frame,
            text="🗑️ Clear Selection",
            command=self.clear_folders,
            bg="#f44336",
            fg="white",
            activebackground="#da190b",
            activeforeground="white",
            **button_style
        )
        clear_btn.pack(side=tk.LEFT, padx=5)
        self._add_hover_effect(clear_btn, "#f44336", "#da190b")

        # Selected Folders Frame with modern styling
        folders_container = tk.Frame(main_container, bg="#2d2d30", relief=tk.FLAT, bd=0)
        folders_container.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Header for folders list
        folders_header = tk.Frame(folders_container, bg="#252526")
        folders_header.pack(fill=tk.X)

        tk.Label(
            folders_header,
            text="📂 Selected Folders",
            font=("Segoe UI", 12, "bold"),
            bg="#252526",
            fg="#ffffff",
            anchor=tk.W
        ).pack(side=tk.LEFT, padx=15, pady=10)

        self.folder_count_label = tk.Label(
            folders_header,
            text="0 folders",
            font=("Segoe UI", 10),
            bg="#252526",
            fg="#858585"
        )
        self.folder_count_label.pack(side=tk.RIGHT, padx=15, pady=10)

        # Listbox with scrollbar
        list_frame = tk.Frame(folders_container, bg="#2d2d30")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        scrollbar = tk.Scrollbar(list_frame, bg="#3e3e42")
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.folder_listbox = tk.Listbox(
            list_frame,
            font=("Consolas", 9),
            bg="#1e1e1e",
            fg="#d4d4d4",
            selectbackground="#094771",
            selectforeground="#ffffff",
            relief=tk.FLAT,
            borderwidth=0,
            highlightthickness=0,
            yscrollcommand=scrollbar.set
        )
        self.folder_listbox.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.folder_listbox.yview)

        # Log Frame with modern styling
        log_container = tk.Frame(main_container, bg="#2d2d30", relief=tk.FLAT)
        log_container.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Log header
        log_header = tk.Frame(log_container, bg="#252526")
        log_header.pack(fill=tk.X)

        tk.Label(
            log_header,
            text="📋 Process Log",
            font=("Segoe UI", 12, "bold"),
            bg="#252526",
            fg="#ffffff",
            anchor=tk.W
        ).pack(side=tk.LEFT, padx=15, pady=10)

        log_frame = tk.Frame(log_container, bg="#2d2d30")
        log_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        self.log_text = ScrolledText(
            log_frame,
            height=10,
            font=("Consolas", 9),
            bg="#1e1e1e",
            fg="#d4d4d4",
            relief=tk.FLAT,
            borderwidth=0,
            insertbackground="#ffffff",
            selectbackground="#094771",
            selectforeground="#ffffff"
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # Generate button with modern styling
        generate_btn = tk.Button(
            main_container,
            text="⚡ Generate Merged Folder",
            command=self.generate_merge,
            font=("Segoe UI", 14, "bold"),
            bg="#2196F3",
            fg="white",
            activebackground="#0b7dda",
            activeforeground="white",
            relief=tk.FLAT,
            cursor="hand2",
            padx=40,
            pady=15,
            borderwidth=0
        )
        generate_btn.pack(pady=(0, 10))
        self._add_hover_effect(generate_btn, "#2196F3", "#0b7dda")

        # Footer with version info
        footer = tk.Label(
            main_container,
            text="v2.0 | Made with ❤️ for FiveM Community",
            font=("Segoe UI", 8),
            bg="#1e1e1e",
            fg="#6e6e6e"
        )
        footer.pack()

    def _add_hover_effect(self, button, normal_color, hover_color):
        """Add hover effect to buttons."""
        def on_enter(e):
            button['background'] = hover_color

        def on_leave(e):
            button['background'] = normal_color

        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

    def select_folders(self):
        """Open folder browser with multi-select support using custom listbox."""
        # Determine initial directory
        default_path = Path(r"d:\Portbaek\Serverfile\resources\[asset]\pb_maps\xea\[meta]\weaponmeta")
        if default_path.exists():
            initial_dir = str(default_path)
        else:
            # Fallback to user's home or current directory
            initial_dir = str(Path.cwd())

        # Ask for parent directory first
        parent_dir = filedialog.askdirectory(
            title="Select parent folder containing weapon folders",
            initialdir=initial_dir
        )

        if not parent_dir:
            return

        parent_path = Path(parent_dir)

        # Get all subdirectories
        try:
            subdirs = sorted([d for d in parent_path.iterdir() if d.is_dir()],
                           key=lambda x: x.name.lower())
        except Exception as e:
            messagebox.showerror("Error", f"Cannot read folder: {e}")
            return

        if not subdirs:
            # If no subfolders, treat current folder as the place to select from
            # Ask if user wants to select this folder itself or go up
            result = messagebox.askyesno(
                "No Subfolders",
                f"No subfolders found in:\n{parent_path}\n\n"
                "Do you want to go up one level?"
            )
            if result:
                # Go up one level
                parent_path = parent_path.parent
                try:
                    subdirs = sorted([d for d in parent_path.iterdir() if d.is_dir()],
                                   key=lambda x: x.name.lower())
                    if not subdirs:
                        messagebox.showwarning("No Folders", "No folders found")
                        return
                except Exception as e:
                    messagebox.showerror("Error", f"Cannot read folder: {e}")
                    return
            else:
                return

        # Create selection dialog with multi-select listbox
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Select Folders from: {parent_path.name}")
        dialog.geometry("700x500")
        dialog.transient(self.root)
        dialog.grab_set()

        # Instructions
        tk.Label(
            dialog,
            text="Use Ctrl+Click for multiple selections, Shift+Click for range",
            font=("Arial", 10, "bold"),
            fg="#2196F3"
        ).pack(pady=10)

        # Path display
        path_frame = tk.Frame(dialog)
        path_frame.pack(pady=5, padx=10, fill=tk.X)

        tk.Label(path_frame, text="Location:", font=("Arial", 9)).pack(side=tk.LEFT)
        tk.Label(path_frame, text=str(parent_path), font=("Arial", 9), fg="#666").pack(side=tk.LEFT, padx=5)

        # Listbox frame
        list_frame = tk.Frame(dialog)
        list_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        folders_listbox = tk.Listbox(
            list_frame,
            selectmode=tk.EXTENDED,  # Enables Ctrl+Click and Shift+Click
            font=("Arial", 10),
            yscrollcommand=scrollbar.set,
            height=15
        )
        folders_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=folders_listbox.yview)

        # Populate listbox
        for folder in subdirs:
            folders_listbox.insert(tk.END, folder.name)

        # Selection counter
        count_var = tk.StringVar(value="0 selected")

        def update_count(*args):
            count = len(folders_listbox.curselection())
            count_var.set(f"{count} folder{'s' if count != 1 else ''} selected")

        folders_listbox.bind("<<ListboxSelect>>", update_count)

        tk.Label(dialog, textvariable=count_var, font=("Arial", 9), fg="#666").pack(pady=5)

        # Buttons
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=10)

        def select_all():
            folders_listbox.select_set(0, tk.END)

        def add_selected():
            selected = folders_listbox.curselection()
            if not selected:
                messagebox.showwarning("No Selection", "Please select at least one folder")
                return

            added = 0
            for idx in selected:
                folder = subdirs[idx]
                if folder not in self.selected_folders:
                    self.selected_folders.append(folder)
                    self.folder_listbox.insert(tk.END, str(folder))
                    self.log(f"✅ Added: {folder.name}\n")
                    added += 1

            # Update folder count
            total = len(self.selected_folders)
            self.folder_count_label.config(text=f"{total} folder{'s' if total != 1 else ''}")

            self.log(f"\n📊 Total: {added} folder(s) added, {total} total selected\n")
            dialog.destroy()

        tk.Button(
            button_frame,
            text="Select All",
            command=select_all,
            padx=15,
            font=("Arial", 9)
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="Add Selected",
            command=add_selected,
            bg="#4CAF50",
            fg="white",
            padx=25,
            font=("Arial", 10, "bold")
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            button_frame,
            text="Cancel",
            command=dialog.destroy,
            padx=15,
            font=("Arial", 9)
        ).pack(side=tk.LEFT, padx=5)

    def clear_folders(self):
        """Clear all selected folders."""
        self.selected_folders.clear()
        self.folder_listbox.delete(0, tk.END)
        self.folder_count_label.config(text="0 folders")
        self.log("🗑️ Cleared all selections\n")

    def generate_merge(self):
        """Generate the merged folder."""
        if len(self.selected_folders) < 2:
            messagebox.showwarning(
                "Insufficient Folders",
                "Please select at least 2 folders to merge"
            )
            return

        # Ask for output folder name
        output_name = filedialog.askdirectory(
            title="Select parent folder for output",
            initialdir=self.selected_folders[0].parent
        )

        if not output_name:
            return

        # Create output folder name
        output_folder = Path(output_name) / "COMBINED_WEAPONS"

        self.log("\n" + "="*50 + "\n")
        self.log("Starting merge process...\n")
        self.log(f"Number of folders: {len(self.selected_folders)}\n")
        self.log("="*50 + "\n\n")

        # Perform merge
        success = self.merger.merge_folders(
            self.selected_folders,
            output_folder,
            log_callback=self.log
        )

        if success:
            messagebox.showinfo(
                "Success",
                f"Successfully merged {len(self.selected_folders)} folders!\n\n"
                f"Output: {output_folder}"
            )
        else:
            messagebox.showerror(
                "Error",
                "Failed to merge folders. Check the log for details."
            )

    def log(self, message: str):
        """Add message to log window."""
        self.log_text.insert(tk.END, message)
        self.log_text.see(tk.END)
        self.root.update()

    def run(self):
        """Run the GUI application."""
        self.root.mainloop()


def main():
    """Main entry point."""
    app = MergerGUI()
    app.run()


if __name__ == "__main__":
    main()
