package com.sergiotejeri.accessdemo.inventory;

/** Immutable inventory data. This demonstration uses synthetic records only. */
public record InventoryItem(String sku, String name, int quantity) { }
