package com.sergiotejeri.accessdemo.inventory;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record CreateInventoryItem(
        @NotBlank @Pattern(regexp = "[A-Z0-9][A-Z0-9-]{2,31}") String sku,
        @NotBlank @Size(max = 100) String name,
        @NotNull @Min(0) @Max(10000) Integer quantity
) {
    InventoryItem toItem() {
        return new InventoryItem(sku, name.strip(), quantity);
    }
}
