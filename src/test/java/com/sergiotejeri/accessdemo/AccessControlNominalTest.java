package com.sergiotejeri.accessdemo;

import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationConverter;
import org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.JwtRequestPostProcessor;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import org.springframework.web.context.WebApplicationContext;

import java.util.List;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;
import static org.hamcrest.Matchers.hasItem;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.jwt;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.setup.SecurityMockMvcConfigurers.springSecurity;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

/**
 * Nominal application paths with Spring Security's supported test identities.
 * No external IdP, credentials, actual JWT serialization or signature validation.
 */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.MOCK)
class AccessControlNominalTest {

    @Autowired
    private WebApplicationContext context;

    // Prevent issuer discovery and isolate the application test from networking.
    // JwtRequestPostProcessor represents an authenticated fictional identity.
    @MockitoBean
    private JwtDecoder decoder;

    @Autowired
    private JwtAuthenticationConverter roleConverter;

    private MockMvc mvc;

    @BeforeEach
    void setUp() {
        mvc = MockMvcBuilders.webAppContextSetup(context)
                .apply(springSecurity())
                .build();
    }

    @ParameterizedTest(name = "AC-READ: {0} can read inventory")
    @ValueSource(strings = {"VIEWER", "OPERATOR", "ADMIN"})
    void authorizedRolesCanReadInventory(String role) throws Exception {
        mvc.perform(get("/api/inventory").with(identity(role)))
                .andExpect(status().isOk())
                .andExpect(content().contentTypeCompatibleWith(MediaType.APPLICATION_JSON))
                .andExpect(jsonPath("$").isArray());
    }

    @ParameterizedTest(name = "AC-WRITE: {0} can register and read an item")
    @ValueSource(strings = {"OPERATOR", "ADMIN"})
    void authorizedRolesCanRegisterAndReadInventory(String role) throws Exception {
        String sku = createItem(role, 3);

        // This represents the normal collaboration between an inventory writer
        // and an authenticated, read-only colleague using the same demo catalog.
        mvc.perform(get("/api/inventory").with(identity("VIEWER")))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$[*].sku", hasItem(sku)));
    }

    @Test
    void duplicateInventoryRegistrationKeepsOriginalQuantity() throws Exception {
        String sku = createItem("OPERATOR", 3);
        String secondRequest = """
                {"sku":"%s","name":"Synthetic inventory item","quantity":9}
                """.formatted(sku);
        mvc.perform(post("/api/inventory")
                        .with(identity("OPERATOR"))
                        .with(csrf())
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(secondRequest))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.status").value(409));

        mvc.perform(get("/api/inventory").with(identity("OPERATOR")))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$[?(@.sku == '" + sku + "')].quantity",
                        org.hamcrest.Matchers.contains(3)));
    }

    @Test
    void administratorCanReadTheInventorySummary() throws Exception {
        String previous = mvc.perform(get("/api/admin/summary").with(identity("ADMIN")))
                .andExpect(status().isOk())
                .andReturn().getResponse().getContentAsString();
        Number previousCount = JsonPath.read(previous, "$.itemCount");
        Number previousQuantity = JsonPath.read(previous, "$.totalQuantity");

        createItem("ADMIN", 7);

        String current = mvc.perform(get("/api/admin/summary").with(identity("ADMIN")))
                .andExpect(status().isOk())
                .andExpect(content().contentTypeCompatibleWith(MediaType.APPLICATION_JSON))
                .andReturn().getResponse().getContentAsString();
        Number currentCount = JsonPath.read(current, "$.itemCount");
        Number currentQuantity = JsonPath.read(current, "$.totalQuantity");
        assertThat(currentCount.longValue()).isEqualTo(previousCount.longValue() + 1);
        assertThat(currentQuantity.longValue()).isEqualTo(previousQuantity.longValue() + 7);
    }

    @ParameterizedTest(name = "AC-MAP: valid roles claim {0}")
    @ValueSource(strings = {"VIEWER", "OPERATOR", "ADMIN"})
    void ordinaryRoleClaimsMapToExpectedAuthorities(String role) {
        // In-memory claim representation passed directly to the real converter;
        // no JWT generation, encoding, signature or networking.
        Jwt principal = Jwt.withTokenValue("synthetic-claim-object")
                .header("alg", "RS256")
                .subject("demo-" + role.toLowerCase(java.util.Locale.ROOT))
                .claim("roles", List.of(role))
                .build();

        var authentication = roleConverter.convert(principal);
        assertThat(authentication).isNotNull();
        assertThat(authentication.getAuthorities())
                .extracting(authority -> authority.getAuthority())
                .contains("ROLE_" + role);
    }
    private String createItem(String role, int quantity) throws Exception {
        // Unique test-only SKU avoids any dependence on execution order.
        String sku = "QA-" + UUID.randomUUID().toString().substring(0, 8).toUpperCase(java.util.Locale.ROOT);
        String name = "Synthetic inventory item";
        String json = """
                {"sku":"%s","name":"%s","quantity":%d}
                """.formatted(sku, name, quantity);
        mvc.perform(post("/api/inventory")
                        .with(identity(role))
                        .with(csrf())
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json))
                .andExpect(status().isCreated())
                .andExpect(content().contentTypeCompatibleWith(MediaType.APPLICATION_JSON))
                .andExpect(jsonPath("$.sku").value(sku))
                .andExpect(jsonPath("$.name").value(name))
                .andExpect(jsonPath("$.quantity").value(quantity));
        return sku;
    }

    private static JwtRequestPostProcessor identity(String role) {
        return jwt()
                .jwt(builder -> builder.subject("demo-" + role.toLowerCase(java.util.Locale.ROOT))
                        .claim("roles", List.of(role)))
                .authorities(new SimpleGrantedAuthority("ROLE_" + role));
    }
}



