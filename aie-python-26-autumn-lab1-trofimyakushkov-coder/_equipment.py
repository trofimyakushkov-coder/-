# from equipment import Item, Player, equip, unequip, SLOTS
#    # переполнение equip unequip
# # двуручное на однонручное   
# def test_two_handed():
#     sword = Item("Мечь", "right_hand", power = 1, two_handed = False)
#     knife = Item("Ножик", "left_hand", power = 1, two_handed = True)
#     p = Player("Леша", level = 3, inventory = [sword, knife], capacity = 2)
#     equip(p, sword)
#     result = equip(p, knife)
#     assert result == True

# # переполнение equip
# def test_overflow_equip():
#     ring1 = Item("кольцо 1", "right_hand", power = 1, two_handed = False)
#     ring2 = Item("кольцо 2", "left_hand", power = 1, two_handed = False)
#     ring3 = Item("кольцо 3", "left_hand", power = 1, two_handed = True)
#     p = Player("Леша", level = 3, inventory = [ring1, ring2, ring3], capacity=1)
#     equip(p, ring2)
#     equip(p, ring1)
#     result = equip(p, ring3)
#     assert result is False

# # переполнение unequip
# def test_overflow_unequip():
#     ring1 = Item("кольцо 1", "right_hand", power = 1, two_handed = False)
#     ring2 = Item("кольцо 2", "left_hand", power = 1, two_handed = False)
#     ring3 = Item("кольцо 3", "left_hand", power = 1, two_handed = True)
#     p = Player("Леша", level = 3, inventory = [ring3], capacity=1)
#     equip(p, ring2)
#     equip(p, ring1)
#     result = unequip(p, ring2)
#     assert result is False

# # пустой предмет это не сломанный премет
# def test_skfmls():
#     sword = Item("Мечь", "right_hand", power = 1, durability = 1, two_handed = False)
#     knife = None
#     p = Player("Леша", level = 3, inventory = [sword, knife], capacity = 2)
#     assert knife is None
#     assert knife not in SLOTS
    
        