package com.sergiotejeri.accessdemo.inventory;

import java.util.Comparator;
import java.util.List;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentMap;

import org.springframework.stereotype.Service;

@Service
public class InventoryService {
    private final ConcurrentMap<String, InventoryItem> items = new ConcurrentHashMap<>();

    public List<InventoryItem> list() {
        return items.values().stream()
                .sorted(Comparator.comparing(InventoryItem::sku))
                .toList();
    }

    public InventoryItem add(CreateInventoryItem request) {
        InventoryItem item = request.toItem();
        if (items.putIfAbsent(item.sku(), item) != null) {
            throw new DuplicateItemException();
        }
        return item;
    }

    public InventorySummary summary() {
        List<InventoryItem> snapshot = list();
        return new InventorySummary(snapshot.size(),
                snapshot.stream().mapToLong(InventoryItem::quantity).sum());
    }
}
