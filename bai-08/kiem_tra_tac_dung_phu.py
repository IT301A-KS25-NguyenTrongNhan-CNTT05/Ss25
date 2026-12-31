def total(prices):
    return sum(prices)


def ai_cheapest(prices, k):
    prices.sort()
    return prices[:k]


def ai_merge(day_orders, night_orders):
    for order in night_orders:
        day_orders.append(order)
    return day_orders


def ai_restock(stock, code, quantity):
    stock[code] = stock.get(code, 0) + quantity
    return stock


def ai_first(prices):
    return prices[0]


def snapshot(arg):
    if isinstance(arg, list):
        return list(arg)
    if isinstance(arg, dict):
        return dict(arg)
    return arg


def check_input(func, args):
    before = [snapshot(arg) for arg in args]
    error_suffix = ""
    try:
        func(*args)
    except Exception as e:
        error_suffix = f" (hàm báo {type(e).__name__})"

    for position, (old, new) in enumerate(zip(before, args), start=1):
        if old != new:
            return f"sửa tham số thứ {position}: {old} → {new}{error_suffix}"
    return f"giữ nguyên dữ liệu{error_suffix}"


if __name__ == "__main__":
    print("total      :", check_input(total, ([30, 10, 20],)))
    print("ai_cheapest:", check_input(ai_cheapest, ([30, 10, 20], 2)))
    print("ai_merge   :", check_input(ai_merge, ([101, 102], [201])))
    print("ai_merge   :", check_input(ai_merge, ([101, 102], [])))
    print("ai_restock :", check_input(ai_restock, ({"SP01": 5}, "SP02", 3)))
    print("ai_first   :", check_input(ai_first, ([],)))