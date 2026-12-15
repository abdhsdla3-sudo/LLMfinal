package com.mineassist.test;

import com.google.gson.GsonBuilder;
import com.mineassist.client.hud.AssistantHud;
import com.mineassist.client.screen.AssistantScreen;
import com.mineassist.network.AssistantDisplayPayload;
import com.mineassist.network.BackendClient;
import com.mojang.blaze3d.platform.InputConstants;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.concurrent.TimeUnit;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.ChatScreen;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import org.lwjgl.glfw.GLFW;

/** Actual game -> submitted Backend -> installed Ollama model -> chat/HUD. No mocks. */
final class SubmissionModelGameTest {
    static void run(ClientGameTestContext context) {
        var results = new ArrayList<Map<String, Object>>();
        String expected = System.getProperty("mineassist.test.expectedModel");
        try {
            var health = BackendClient.getInstance().health().get(5, TimeUnit.SECONDS);
            if (health.llm() == null || !expected.equals(health.llm().model())
                || !health.llm().configured()) throw new AssertionError("Unexpected actual Backend/model");
        } catch (Exception failure) { throw new AssertionError("Submitted Backend not reachable", failure); }
        context.runOnClient(client -> {
            client.getWindow().setWindowed(1440, 900);
            client.options.guiScale().set(2);
            client.options.chatHeightFocused().set(1.0);
            client.options.chatWidth().set(1.0);
            client.resizeDisplay();
        });
        try (TestSingleplayerContext world = context.worldBuilder().create()) {
            world.getServer().runOnServer(server -> {
                var player = server.getPlayerList().getPlayers().getFirst();
                player.setHealth(7);
                player.getFoodData().setFoodLevel(13);
                player.getInventory().setItem(0, new ItemStack(Items.IRON_PICKAXE));
                player.getInventory().setItem(9, new ItemStack(Items.BREAD, 3));
                player.getInventory().setItem(10, new ItemStack(Items.TORCH, 16));
            });
            context.runOnClient(client -> KeyMapping.click(InputConstants.Type.KEYSYM.getOrCreate(GLFW.GLFW_KEY_K)));
            context.waitFor(client -> client.screen instanceof AssistantScreen, 600);
            context.runOnClient(client -> client.screen.children().stream().filter(EditBox.class::isInstance)
                .map(EditBox.class::cast).findFirst().orElseThrow().setValue("나 지금 광질 가도 돼?"));
            context.takeScreenshot("submission-question-window");
            long started = System.nanoTime();
            context.runOnClient(client -> client.screen.keyPressed(new KeyEvent(GLFW.GLFW_KEY_ENTER, 0, 0)));
            capture(context, results, "survival", "나 지금 광질 가도 돼?", null, started);

            // Powered wire on one side, lamp on the repeater's input side (reversed).
            world.getServer().runOnServer(server -> {
                var level = server.overworld();
                for (BlockPos p : BlockPos.betweenClosed(-1, 3, 1, 6, 3, 8))
                    level.setBlock(p, Blocks.STONE.defaultBlockState(), 3);
                level.setBlock(new BlockPos(1, 4, 3), Blocks.REDSTONE_BLOCK.defaultBlockState(), 3);
                level.setBlock(new BlockPos(2, 4, 3), Blocks.REDSTONE_WIRE.defaultBlockState(), 3);
                level.setBlock(new BlockPos(3, 4, 3), Blocks.REPEATER.defaultBlockState()
                    .setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.EAST), 3);
                level.setBlock(new BlockPos(4, 4, 3), Blocks.REDSTONE_LAMP.defaultBlockState(), 3);
                server.getCommands().performPrefixedCommand(server.createCommandSourceStack(), "tp @p 4.5 4 7.5 180 15.65");
            });
            context.waitTicks(10);
            var previous = context.computeOnClient(client -> current());
            started = System.nanoTime();
            world.getServer().runOnServer(server -> {
                var player = server.getPlayerList().getPlayers().getFirst();
                server.getCommands().performPrefixedCommand(player.createCommandSourceStack(), "ai 이 램프가 왜 안 켜져?");
            });
            capture(context, results, "redstone", "이 램프가 왜 안 켜져?", previous, started);
        } finally {
            var report = new LinkedHashMap<String, Object>();
            report.put("model", expected);
            report.put("minecraft", "1.21.10");
            report.put("cases", results);
            report.put("scope", "Game-to-model integration; not an accuracy benchmark");
            try {
                Files.writeString(Path.of("submission-results.json"),
                    new GsonBuilder().disableHtmlEscaping().setPrettyPrinting().create().toJson(report), StandardCharsets.UTF_8);
            } catch (java.io.IOException failure) { throw new AssertionError("Could not save game evidence", failure); }
        }
    }

    private static void capture(ClientGameTestContext context, ArrayList<Map<String, Object>> results,
        String id, String question, AssistantDisplayPayload previous, long started) {
        context.waitFor(client -> current() != null && current() != previous, 1800);
        var payload = context.computeOnClient(client -> current());
        var row = new LinkedHashMap<String, Object>();
        row.put("id", id); row.put("question", question); row.put("mode", payload.mode());
        row.put("llmStatus", payload.llmStatus()); row.put("answer", payload.answer());
        row.put("elapsedSeconds", (System.nanoTime() - started) / 1_000_000_000.0);
        results.add(row);
        context.runOnClient(client -> client.setScreen(new ChatScreen("", false)));
        context.waitTicks(5);
        context.takeScreenshot("submission-" + id + "-answer");
        context.runOnClient(client -> client.setScreen(null));
        if (!payload.llmStatus().equals("generated") || payload.answer().isBlank())
            throw new AssertionError("Actual model generation missing: " + id + " / " + payload.llmStatus());
        context.runOnClient(client -> {
            if (MineAssistClientGameTest.chatMessages(client).stream().noneMatch(m -> m.content().getString().contains("MineAssist")))
                throw new AssertionError("Chat display missing");
        });
    }

    private static AssistantDisplayPayload current() {
        try {
            var field = AssistantHud.class.getDeclaredField("current"); field.setAccessible(true);
            return (AssistantDisplayPayload) field.get(null);
        } catch (ReflectiveOperationException failure) { throw new AssertionError(failure); }
    }
}
