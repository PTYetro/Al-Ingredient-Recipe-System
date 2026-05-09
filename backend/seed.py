"""Seed initial data for the YOLO recipe system.

Public dataset reference: the YOLOv5n weights used here come from the COCO
dataset, which contains 10 food-related classes (banana, apple, sandwich,
orange, broccoli, carrot, hot dog, pizza, donut, cake) — those become the
detectable ingredients. Recipes are seeded around these plus a few common
companions (egg, flour, sugar, etc.) so recommendations land naturally.
"""

from models import (
    db,
    User,
    Ingredient,
    Recipe,
    RecipeIngredient,
    Favorite,
    CookRecord,
    Dataset,
    ModelVersion,
    TrainTask,
)


COCO_INGREDIENTS = [
    ("香蕉", "banana", "fruit"),
    ("苹果", "apple", "fruit"),
    ("三明治", "sandwich", "fastfood"),
    ("橙子", "orange", "fruit"),
    ("西兰花", "broccoli", "vegetable"),
    ("胡萝卜", "carrot", "vegetable"),
    ("热狗", "hot dog", "fastfood"),
    ("比萨", "pizza", "fastfood"),
    ("甜甜圈", "donut", "dessert"),
    ("蛋糕", "cake", "dessert"),
]

EXTRA_INGREDIENTS = [
    ("鸡蛋", "egg", "protein"),
    ("面粉", "flour", "grain"),
    ("白糖", "sugar", "seasoning"),
    ("牛奶", "milk", "dairy"),
    ("黄油", "butter", "dairy"),
    ("奶酪", "cheese", "dairy"),
    ("酸奶", "yogurt", "dairy"),
    ("橄榄油", "olive oil", "seasoning"),
    ("盐", "salt", "seasoning"),
    ("黑胡椒", "black pepper", "seasoning"),
    ("大蒜", "garlic", "vegetable"),
    ("洋葱", "onion", "vegetable"),
    ("土豆", "potato", "vegetable"),
    ("番茄", "tomato", "vegetable"),
    ("生菜", "lettuce", "vegetable"),
    ("火腿", "ham", "protein"),
    ("培根", "bacon", "protein"),
    ("鸡胸肉", "chicken breast", "protein"),
    ("吐司", "toast bread", "grain"),
    ("巧克力", "chocolate", "dessert"),
    ("柠檬", "lemon", "fruit"),
    ("草莓", "strawberry", "fruit"),
    ("蓝莓", "blueberry", "fruit"),
    ("蜂蜜", "honey", "seasoning"),
    ("番茄酱", "ketchup", "seasoning"),
]


RECIPES = [
    {
        "title": "香蕉燕麦松饼",
        "description": "香蕉自带甜味，搭配燕麦做出健康早餐松饼，柔软且不腻。",
        "difficulty": "easy",
        "cook_minutes": 20,
        "ingredients": [("香蕉", "2根"), ("鸡蛋", "2个"), ("面粉", "100g"),
                        ("牛奶", "120ml"), ("白糖", "20g")],
        "steps": "1. 香蕉用叉子压成泥。\n2. 加入鸡蛋、牛奶、白糖搅匀。\n3. 筛入面粉拌成面糊。\n4. 平底锅小火两面各煎2分钟即可。",
    },
    {
        "title": "苹果肉桂派",
        "description": "经典美式苹果派，外皮酥脆内馅酸甜，下午茶必备。",
        "difficulty": "medium",
        "cook_minutes": 60,
        "ingredients": [("苹果", "3个"), ("面粉", "200g"), ("黄油", "100g"),
                        ("白糖", "60g"), ("鸡蛋", "1个")],
        "steps": "1. 苹果切片用糖腌出汁。\n2. 黄油揉入面粉做派皮。\n3. 派皮铺底后填苹果馅。\n4. 180度烤箱40分钟金黄即可。",
    },
    {
        "title": "经典火腿三明治",
        "description": "5分钟的快手早餐，吐司+火腿+生菜+奶酪，营养均衡。",
        "difficulty": "easy",
        "cook_minutes": 5,
        "ingredients": [("三明治", "1份"), ("吐司", "2片"), ("火腿", "2片"),
                        ("奶酪", "1片"), ("生菜", "2片")],
        "steps": "1. 吐司微烤。\n2. 依次铺生菜、火腿、奶酪。\n3. 合上即可装盘。",
    },
    {
        "title": "鲜橙果汁沙冰",
        "description": "夏日清凉饮品，橙子+柠檬榨汁，加冰块打成沙冰。",
        "difficulty": "easy",
        "cook_minutes": 10,
        "ingredients": [("橙子", "3个"), ("柠檬", "半个"), ("白糖", "10g"),
                        ("蜂蜜", "1勺")],
        "steps": "1. 橙子柠檬榨汁。\n2. 加蜂蜜白糖搅匀。\n3. 倒入冰沙杯加冰打30秒。",
    },
    {
        "title": "蒜蓉西兰花",
        "description": "家常下饭菜，西兰花清脆，大蒜香气浓郁。",
        "difficulty": "easy",
        "cook_minutes": 15,
        "ingredients": [("西兰花", "1棵"), ("大蒜", "5瓣"), ("橄榄油", "适量"),
                        ("盐", "适量")],
        "steps": "1. 西兰花掰小朵焯水30秒。\n2. 蒜切末爆香。\n3. 倒入西兰花翻炒加盐出锅。",
    },
    {
        "title": "胡萝卜炖牛肉",
        "description": "胡萝卜的天然甜味与牛肉融合，炖出浓郁汤汁。",
        "difficulty": "medium",
        "cook_minutes": 75,
        "ingredients": [("胡萝卜", "2根"), ("洋葱", "1个"), ("土豆", "2个"),
                        ("番茄", "2个"), ("盐", "适量"), ("黑胡椒", "适量")],
        "steps": "1. 食材切块。\n2. 牛肉焯水后与蔬菜入锅。\n3. 加水没过食材，慢炖一小时。\n4. 调味出锅。",
    },
    {
        "title": "美式经典热狗",
        "description": "球场风味热狗，番茄酱与黄芥末是灵魂。",
        "difficulty": "easy",
        "cook_minutes": 10,
        "ingredients": [("热狗", "2根"), ("吐司", "2片"), ("番茄酱", "适量"),
                        ("洋葱", "半个")],
        "steps": "1. 热狗肠两面煎香。\n2. 面包夹入热狗肠。\n3. 撒洋葱粒淋番茄酱。",
    },
    {
        "title": "玛格丽特比萨",
        "description": "番茄、奶酪、罗勒的极简组合，最纯粹的意式风味。",
        "difficulty": "medium",
        "cook_minutes": 35,
        "ingredients": [("比萨", "1张饼"), ("番茄", "2个"), ("奶酪", "100g"),
                        ("橄榄油", "适量"), ("盐", "适量")],
        "steps": "1. 番茄熬成酱抹饼底。\n2. 撒奶酪丝。\n3. 200度烤12分钟。\n4. 出炉淋橄榄油。",
    },
    {
        "title": "原味甜甜圈",
        "description": "下午茶人气甜点，外裹白糖外脆里软。",
        "difficulty": "medium",
        "cook_minutes": 60,
        "ingredients": [("甜甜圈", "8个量"), ("面粉", "300g"), ("鸡蛋", "1个"),
                        ("白糖", "50g"), ("牛奶", "150ml"), ("黄油", "30g")],
        "steps": "1. 面粉加酵母牛奶发酵。\n2. 擀面切环形。\n3. 油温170度炸至金黄。\n4. 裹白糖即可。",
    },
    {
        "title": "巧克力海绵蛋糕",
        "description": "经典生日蛋糕底胚，蓬松湿润，可裱花可直接食用。",
        "difficulty": "hard",
        "cook_minutes": 75,
        "ingredients": [("蛋糕", "1个6寸"), ("鸡蛋", "4个"), ("面粉", "100g"),
                        ("白糖", "80g"), ("巧克力", "50g"), ("黄油", "60g")],
        "steps": "1. 蛋黄蛋白分离。\n2. 蛋白打发至硬性。\n3. 蛋黄糊与面粉巧克力液混合。\n4. 翻拌入蛋白霜烤箱150度烤45分钟。",
    },
    {
        "title": "苹果香蕉双拼奶昔",
        "description": "两种水果一杯下肚，无加工糖，健康饱腹。",
        "difficulty": "easy",
        "cook_minutes": 5,
        "ingredients": [("苹果", "1个"), ("香蕉", "1根"), ("牛奶", "200ml"),
                        ("酸奶", "100g"), ("蜂蜜", "适量")],
        "steps": "1. 水果切块。\n2. 入料理机加奶打60秒。\n3. 加蜂蜜调味。",
    },
    {
        "title": "西兰花胡萝卜炒虾仁",
        "description": "蔬菜的清甜搭配虾仁的鲜，色彩漂亮也下饭。",
        "difficulty": "easy",
        "cook_minutes": 20,
        "ingredients": [("西兰花", "半棵"), ("胡萝卜", "1根"), ("大蒜", "3瓣"),
                        ("橄榄油", "适量"), ("盐", "适量")],
        "steps": "1. 西兰花胡萝卜切块焯水。\n2. 蒜末爆香虾仁。\n3. 加蔬菜翻炒调味。",
    },
    {
        "title": "胡萝卜苹果汁",
        "description": "天然 β-胡萝卜素饮品，颜色橙亮口感清甜。",
        "difficulty": "easy",
        "cook_minutes": 10,
        "ingredients": [("胡萝卜", "2根"), ("苹果", "2个"), ("柠檬", "半个")],
        "steps": "1. 食材去皮切块。\n2. 榨汁机榨汁过滤。\n3. 加柠檬汁提味。",
    },
    {
        "title": "蓝莓酸奶蛋糕",
        "description": "免烤的低糖甜品，蓝莓的酸甜与酸奶完美融合。",
        "difficulty": "medium",
        "cook_minutes": 90,
        "ingredients": [("蛋糕", "1份"), ("蓝莓", "150g"), ("酸奶", "300g"),
                        ("奶酪", "150g"), ("白糖", "40g")],
        "steps": "1. 奶油奶酪与酸奶搅匀。\n2. 拌入白糖与蓝莓。\n3. 倒入模具冷藏4小时。",
    },
    {
        "title": "草莓甜甜圈",
        "description": "粉嫩草莓淋面甜甜圈，下午茶颜值担当。",
        "difficulty": "medium",
        "cook_minutes": 50,
        "ingredients": [("甜甜圈", "6个量"), ("草莓", "100g"), ("白糖", "80g"),
                        ("面粉", "260g"), ("黄油", "30g"), ("鸡蛋", "1个")],
        "steps": "1. 揉面发酵切圈油炸。\n2. 草莓打泥煮稠为淋面。\n3. 甜甜圈蘸淋面冷却即可。",
    },
    {
        "title": "夏威夷比萨",
        "description": "菠萝甜+火腿咸的争议风味，喜欢的人停不下来。",
        "difficulty": "medium",
        "cook_minutes": 35,
        "ingredients": [("比萨", "1张饼"), ("火腿", "100g"), ("奶酪", "120g"),
                        ("番茄酱", "适量"), ("洋葱", "半个")],
        "steps": "1. 饼底涂番茄酱。\n2. 铺火腿洋葱奶酪。\n3. 220度烤12分钟。",
    },
    {
        "title": "鸡胸肉牛油果三明治",
        "description": "高蛋白低脂的健身餐，鸡胸肉煎香配生菜番茄。",
        "difficulty": "easy",
        "cook_minutes": 20,
        "ingredients": [("三明治", "1份"), ("吐司", "2片"), ("鸡胸肉", "150g"),
                        ("生菜", "2片"), ("番茄", "1个")],
        "steps": "1. 鸡胸肉腌后煎熟切片。\n2. 吐司抹酱铺生菜番茄。\n3. 加鸡肉合上切对半。",
    },
    {
        "title": "焦糖布丁蛋糕",
        "description": "上层布丁下层蛋糕一锅成，老少皆宜。",
        "difficulty": "hard",
        "cook_minutes": 90,
        "ingredients": [("蛋糕", "1份"), ("鸡蛋", "4个"), ("牛奶", "300ml"),
                        ("白糖", "100g"), ("面粉", "60g")],
        "steps": "1. 白糖熬焦糖入模。\n2. 蛋液牛奶过筛倒上层。\n3. 蛋糕糊轻倒水浴烤45分钟。",
    },
    {
        "title": "苹果西兰花沙拉",
        "description": "脆苹果+西兰花+核桃，淋酸奶酱清爽不腻。",
        "difficulty": "easy",
        "cook_minutes": 15,
        "ingredients": [("苹果", "1个"), ("西兰花", "半棵"), ("酸奶", "100g"),
                        ("柠檬", "半个"), ("盐", "少许")],
        "steps": "1. 西兰花焯水冰镇。\n2. 苹果切丁。\n3. 拌入酸奶柠檬汁。",
    },
    {
        "title": "奶油蘑菇热狗卷",
        "description": "热狗肠裹千层酥皮，咬一口流心。",
        "difficulty": "medium",
        "cook_minutes": 30,
        "ingredients": [("热狗", "4根"), ("面粉", "200g"), ("黄油", "80g"),
                        ("鸡蛋", "1个"), ("奶酪", "50g")],
        "steps": "1. 面粉黄油揉酥皮。\n2. 切条裹热狗刷蛋液。\n3. 200度烤20分钟。",
    },
    {
        "title": "橙香胡萝卜浓汤",
        "description": "浓郁奶香与橙子的清新平衡，色彩温暖。",
        "difficulty": "easy",
        "cook_minutes": 30,
        "ingredients": [("胡萝卜", "3根"), ("橙子", "1个"), ("洋葱", "1个"),
                        ("黄油", "20g"), ("牛奶", "150ml"), ("盐", "适量")],
        "steps": "1. 洋葱黄油炒香加胡萝卜煮软。\n2. 打成浓汤。\n3. 加牛奶橙汁调味。",
    },
    {
        "title": "蜂蜜柠檬蛋糕",
        "description": "清香解腻的柠檬磅蛋糕，常温存放风味更佳。",
        "difficulty": "medium",
        "cook_minutes": 60,
        "ingredients": [("蛋糕", "1份"), ("鸡蛋", "3个"), ("面粉", "150g"),
                        ("白糖", "70g"), ("黄油", "120g"), ("柠檬", "1个"),
                        ("蜂蜜", "30g")],
        "steps": "1. 黄油打发加糖蛋液。\n2. 拌入面粉柠檬汁。\n3. 175度烤45分钟，出炉刷蜂蜜。",
    },
    {
        "title": "番茄奶酪比萨",
        "description": "双倍番茄双倍奶酪，孩子最爱的配方。",
        "difficulty": "medium",
        "cook_minutes": 30,
        "ingredients": [("比萨", "1张饼"), ("番茄", "3个"), ("奶酪", "150g"),
                        ("橄榄油", "适量"), ("黑胡椒", "适量")],
        "steps": "1. 番茄切片铺底。\n2. 大量奶酪覆盖。\n3. 220度烤10分钟。",
    },
    {
        "title": "经典法式可丽饼三明治",
        "description": "薄如纸的可丽饼裹住火腿奶酪生菜，巴黎风味。",
        "difficulty": "medium",
        "cook_minutes": 25,
        "ingredients": [("三明治", "1份"), ("面粉", "100g"), ("鸡蛋", "2个"),
                        ("牛奶", "200ml"), ("火腿", "2片"), ("奶酪", "1片"), ("生菜", "1片")],
        "steps": "1. 面糊静置摊薄饼。\n2. 摊好饼铺火腿奶酪。\n3. 折叠对半。",
    },
    {
        "title": "草莓蓝莓奶昔甜甜圈",
        "description": "甜甜圈搭配双莓奶昔，颜色超治愈。",
        "difficulty": "easy",
        "cook_minutes": 15,
        "ingredients": [("甜甜圈", "2个"), ("草莓", "80g"), ("蓝莓", "60g"),
                        ("酸奶", "200g"), ("蜂蜜", "1勺")],
        "steps": "1. 草莓蓝莓与酸奶打成奶昔。\n2. 倒杯加蜂蜜。\n3. 配甜甜圈装盘。",
    },
    {
        "title": "意式番茄西兰花炒面",
        "description": "西兰花保留爽脆，番茄酱浓郁包裹意面。",
        "difficulty": "easy",
        "cook_minutes": 25,
        "ingredients": [("西兰花", "半棵"), ("番茄", "2个"), ("番茄酱", "2勺"),
                        ("大蒜", "4瓣"), ("橄榄油", "适量"), ("盐", "适量")],
        "steps": "1. 番茄炒成酱。\n2. 加西兰花番茄酱炒匀。\n3. 拌煮好的意面。",
    },
    {
        "title": "黑椒培根三明治",
        "description": "培根的咸香和黑胡椒的辛辣，醒脑早餐。",
        "difficulty": "easy",
        "cook_minutes": 10,
        "ingredients": [("三明治", "1份"), ("吐司", "2片"), ("培根", "3条"),
                        ("生菜", "2片"), ("番茄", "1个"), ("黑胡椒", "适量")],
        "steps": "1. 培根煎脆。\n2. 吐司烤香铺生菜。\n3. 叠培根番茄洒黑胡椒。",
    },
    {
        "title": "经典美式甜甜圈",
        "description": "原味油炸甜甜圈，糖霜白雪洒满表面。",
        "difficulty": "medium",
        "cook_minutes": 60,
        "ingredients": [("甜甜圈", "10个量"), ("面粉", "320g"), ("鸡蛋", "1个"),
                        ("牛奶", "160ml"), ("白糖", "60g"), ("黄油", "30g")],
        "steps": "1. 面团发酵成形。\n2. 入油锅炸至金黄。\n3. 撒糖霜。",
    },
    {
        "title": "番茄洋葱热狗汤",
        "description": "暖胃汤底配热狗肠片，深夜慰藉。",
        "difficulty": "easy",
        "cook_minutes": 25,
        "ingredients": [("热狗", "2根"), ("番茄", "3个"), ("洋葱", "1个"),
                        ("土豆", "1个"), ("橄榄油", "适量"), ("盐", "适量")],
        "steps": "1. 洋葱炒香加番茄熬汤。\n2. 加土豆煮软。\n3. 放入热狗片煮3分钟。",
    },
    {
        "title": "苹果橙子热饮",
        "description": "冬日热水果茶，香料的温暖与水果的鲜活。",
        "difficulty": "easy",
        "cook_minutes": 15,
        "ingredients": [("苹果", "1个"), ("橙子", "1个"), ("柠檬", "1片"),
                        ("蜂蜜", "适量")],
        "steps": "1. 水果切块入热水煮。\n2. 加柠檬蜂蜜。\n3. 小火10分钟出汤。",
    },
]


def seed_data():
    if User.query.count() > 0:
        return

    admin = User(username="admin", password="admin", role="admin", nickname="超级管理员")
    nutritionist = User(username="dietitian", password="123456", role="nutritionist", nickname="营养师小王")
    alice = User(username="alice", password="123456", role="user", nickname="爱丽丝")
    bob = User(username="bob", password="123456", role="user", nickname="小鲍勃")
    charlie = User(username="charlie", password="123456", role="user", nickname="查理")
    db.session.add_all([admin, nutritionist, alice, bob, charlie])
    db.session.flush()

    ingredient_lookup = {}
    for cn, en, cat in COCO_INGREDIENTS + EXTRA_INGREDIENTS:
        ing = Ingredient(name=cn, name_en=en, category=cat)
        db.session.add(ing)
        ingredient_lookup[cn] = ing
    db.session.flush()

    authors = [admin, nutritionist, alice, bob, charlie]
    for idx, recipe_data in enumerate(RECIPES):
        author = authors[idx % len(authors)]
        if author.role == "user":
            author = nutritionist
        r = Recipe(
            title=recipe_data["title"],
            description=recipe_data["description"],
            steps=recipe_data["steps"],
            difficulty=recipe_data["difficulty"],
            cook_minutes=recipe_data["cook_minutes"],
            status="approved",
            author_id=author.id,
        )
        db.session.add(r)
        db.session.flush()
        for ing_name, amount in recipe_data["ingredients"]:
            ing = ingredient_lookup.get(ing_name)
            if not ing:
                ing = Ingredient(name=ing_name, category="other")
                db.session.add(ing)
                db.session.flush()
                ingredient_lookup[ing_name] = ing
            db.session.add(RecipeIngredient(
                recipe_id=r.id, ingredient_id=ing.id, amount=amount,
            ))

    db.session.flush()

    recipe_ids = [r.id for r in Recipe.query.all()]
    fav_pairs = [
        (alice.id, recipe_ids[0]),
        (alice.id, recipe_ids[3]),
        (alice.id, recipe_ids[10]),
        (bob.id, recipe_ids[1]),
        (bob.id, recipe_ids[6]),
        (bob.id, recipe_ids[7]),
        (charlie.id, recipe_ids[9]),
        (charlie.id, recipe_ids[14]),
    ]
    for uid, rid in fav_pairs:
        db.session.add(Favorite(user_id=uid, recipe_id=rid))

    cook_pairs = [
        (alice.id, recipe_ids[0], 5, "孩子非常喜欢，下次多做点。"),
        (alice.id, recipe_ids[3], 4, "甜度适中。"),
        (bob.id, recipe_ids[1], 5, "皮酥馅甜，再加一勺肉桂更香。"),
        (bob.id, recipe_ids[6], 4, "热狗肠用了进口的，效果好。"),
        (charlie.id, recipe_ids[9], 5, "成功的生日蛋糕底！"),
        (charlie.id, recipe_ids[14], 4, "颜色超治愈。"),
    ]
    for uid, rid, rating, note in cook_pairs:
        db.session.add(CookRecord(user_id=uid, recipe_id=rid, rating=rating,
                                  status="done", note=note))

    db.session.add(Dataset(
        name="COCO 食材子集 v1",
        description="基于 COCO 公开数据集筛选 10 类常见食材：banana/apple/sandwich/orange/broccoli/carrot/hot dog/pizza/donut/cake",
        image_count=8200,
        class_count=10,
        source="COCO",
    ))
    db.session.add(Dataset(
        name="自采食材数据集 v1",
        description="补充冷门食材的自采图，约 1500 张",
        image_count=1542,
        class_count=15,
        source="custom",
    ))

    db.session.add(ModelVersion(
        name="yolov5n-coco-v7.0",
        weight_path="weights/yolov5n.onnx",
        map50=0.450,
        note="官方 COCO 预训练模型，作为基线。",
        is_active=True,
    ))
    db.session.add(ModelVersion(
        name="yolov5n-food-finetune-v1",
        weight_path="weights/yolov5n_food_v1.onnx",
        map50=0.612,
        note="在 COCO 食材子集上微调 50 epoch。",
        is_active=False,
    ))

    # Seed a few train task rows so the management page is non-empty in screenshots.
    # Use absolute timestamps so simulate_progress() leaves them in the desired states.
    from datetime import datetime, timedelta
    now = datetime.utcnow()
    db.session.add(TrainTask(
        name="yolov5n_food_v1_baseline",
        epochs=50, current_epoch=50,
        status="done", loss=0.187, accuracy=0.913, map50=0.612,
        note="COCO 食材子集首次微调，基线模型",
        created_at=now - timedelta(hours=8),
        finished_at=now - timedelta(hours=2),
    ))
    db.session.add(TrainTask(
        name="yolov5n_food_v2_aug",
        epochs=80, current_epoch=42,
        status="running", loss=0.342, accuracy=0.851, map50=0.553,
        note="加入 mosaic 数据增强后续训练",
        created_at=now - timedelta(minutes=20),
    ))
    db.session.add(TrainTask(
        name="yolov5n_food_v3_test",
        epochs=20, current_epoch=6,
        status="failed", loss=2.13, accuracy=0.21, map50=0.05,
        note="学习率配置错误，已中止",
        created_at=now - timedelta(days=1, hours=2),
        finished_at=now - timedelta(days=1, hours=1, minutes=40),
    ))

    db.session.commit()
